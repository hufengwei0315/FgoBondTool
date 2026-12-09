#  pip3 install xlsxwriter
import json
import os
import xlsxwriter as xw
from itertools import groupby
from collections import defaultdict

from bond_calc import bond_fields, need_columns, need_values


# ----------------------------
# 定义从者羁绊信息的数据类
# ----------------------------
class SvtData:
    def __init__(self, svt_id, svtId, mcLink, bondPoint, bondLevel, bondLeft,
                 treasureDeviceLv1, cost, need=None):
        self.id = svt_id
        self.svtId = svtId
        self.mcLink = mcLink
        self.bondPoint = bondPoint
        self.bondLevel = bondLevel
        self.bondLeft = bondLeft
        self.treasureDeviceLv1 = treasureDeviceLv1
        self.cost = cost
        # {目标等级: 还差点数}，None 表示该从者没有这一级
        self.need = need or {}


def to_svt(d):
    """dict -> SvtData，统一入口。"""
    return SvtData(d["id"], d["svtId"], d["mcLink"], d["bondPoint"],
                   d["bondLevel"], d["bondLeft"], d["treasureDeviceLv1"],
                   d["cost"], d.get("need"))


# ----------------------------
# 按羁绊剩余点数排序
# ----------------------------
def sortData(items):
    svtList = [to_svt(d) for d in items]
    svtList.sort(key=lambda x: x.bondLeft)
    return svtList


# ----------------------------
# 按羁绊等级排序
# ----------------------------
def sortDatalv(items):
    svtList = [to_svt(d) for d in items]
    svtList.sort(key=lambda x: x.bondLevel)
    return svtList


# ----------------------------
# 按羁绊等级分组
# ----------------------------
def groupData(dataList):
    ltsg = groupby(dataList, key=lambda x: x.bondLevel)
    return ltsg


# ----------------------------
# 一行要写的单元格：基本信息 + 各目标等级缺口
# ----------------------------
def row_of(svt):
    return [svt.id, svt.svtId, svt.mcLink, svt.bondPoint, svt.bondLevel,
            svt.bondLeft, svt.cost] + need_values(svt.need)


# ----------------------------
# 将数据写入 Excel 表格（单个羁绊等级分组）
# ----------------------------
def write_data_to_excel(worksheet, svtList, i):
    dataList = [
        {
            "id": svt.id,
            "svtId": svt.svtId,
            "mcLink": svt.mcLink,
            "bondPoint": svt.bondPoint,
            "bondLevel": svt.bondLevel,
            "bondLeft": svt.bondLeft,
            "treasureDeviceLv1": svt.treasureDeviceLv1,
            "cost": svt.cost,
            "need": svt.need,
        }
        for svt in svtList
    ]
    # 按剩余羁绊点排序
    svtListAfter = sortData(dataList)

    # 写入每一行
    for svt in svtListAfter:
        worksheet.write_row(f"A{i}", row_of(svt))
        i += 1
    return i


# ----------------------------
# 写入 Excel 的每个职阶工作表
# ----------------------------
def writeClassData(data_list, workbook, name):
    title = ['从者id', '从者编号', '名称', '羁绊点', '羁绊等级', '剩余羁绊点', 'Cost'] + need_columns()
    worksheet0 = workbook.add_worksheet(name)
    worksheet0.write_row('A1', title)  # 从A1单元格开始写入表头
    writeGroup(groupData(sortDatalv(data_list)), worksheet0, workbook)


# ----------------------------
# 按等级分组并写入 Excel
# ----------------------------
def writeGroup(groupLevel, worksheet, workbook):
    i = 2  # 从第二行开始写入数据
    title_format = workbook.add_format({
        'bold': True,              # 加粗
        'align': 'center',         # 水平居中
        'valign': 'vcenter',       # 垂直居中
        'bg_color': '#DDDDDD',     # 背景浅灰
        'border': 1,               # 边框
    })
    for key, group in groupLevel:
        worksheet.write_row('A' + str(i), ["羁绊等级" + str(key)], title_format)
        i += 1
        i = write_data_to_excel(worksheet, list(group), i)


# ----------------------------
# 主函数：按职阶分类并生成 Excel
# ----------------------------
CLASS_GROUP = {
    "10": "Saber",
    "20": "Archer",
    "30": "Lancer",
    "40": "Rider",
    "50": "Caster",
    "60": "Assassin",
    "70": "Berserker",
    "80": "Extra1", "90": "Extra1", "110": "Extra1", "230": "Extra1",
    "100": "Extra2", "250": "Extra2", "280": "Extra2", "330": "Extra2", "400": "Extra2",
}


def class_of(svt_id):
    """从者 id 去掉末 4 位得到职阶前缀。"""
    group_key = str(svt_id)[:-4]
    return CLASS_GROUP.get(group_key, "")


def data_open_excel_lv(list0):
    workbook = xw.Workbook('职阶羁绊文件.xlsx')
    grouped = defaultdict(list)
    for item in list0:
        grouped[class_of(item["id"])].append(item)

    for key, group_items in grouped.items():
        writeClassData(group_items, workbook, key)

    workbook.close()
    print('✅ 职阶羁绊文件已生成')


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(f.read())


if __name__ == "__main__":
    if os.path.exists("职阶羁绊文件.xlsx"):
        print('✅职阶羁绊文件过期文件已删除')
        os.remove("职阶羁绊文件.xlsx")

    svt_data = load_json("bond_servant.json")
    svt_index = {x['idX']: x for x in svt_data}
    user_dic = load_json("result.json")

    collection = user_dic['cache']['replaced']['userSvtCollection']

    # ----------------------------
    # 生成从者数据集合
    # ----------------------------
    totalList = []
    for item in collection:
        bond_point_level = int(item['friendshipRank'])
        point = int(item['friendship'])
        svt_id = int(item['svtId'])
        treasureDeviceLv1 = int(item['treasureDeviceLv1'])
        status = int(item['status'])
        if bond_point_level < 0 or status != 2:
            continue

        svt = svt_index.get(svt_id)
        if svt is None:
            continue

        cost = svt['cost']
        if cost not in (16, 12, 7, 4, 3, 0):
            continue

        # 满羁绊时没有下一级数据，剩余点数记为 0，但仍要写入表格
        bond_left, need = bond_fields(svt['servantBondGrowthList'], point, bond_point_level)
        totalList.append({
            "id": svt['idX'],
            "svtId": svt['collectionNo'],
            "mcLink": svt['mcLink'],
            "bondPoint": point,
            "bondLevel": bond_point_level,
            "bondLeft": bond_left,
            "treasureDeviceLv1": treasureDeviceLv1,
            "cost": cost,
            "need": need,
        })

    data_open_excel_lv(totalList)
