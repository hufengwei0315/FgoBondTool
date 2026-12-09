#  pip3 install xlsxwriter
import json
import os
import xlsxwriter as xw
from itertools import groupby

from bond_calc import bond_fields, need_columns, need_values


class SvtData:
    def __init__(self, svt_id, svtId, mcLink, bondPoint, bondLevel, bondLeft,
                 treasureDeviceLv1, need=None):
        self.id = svt_id
        self.svtId = svtId
        self.mcLink = mcLink
        self.bondPoint = bondPoint
        self.bondLevel = bondLevel
        self.bondLeft = bondLeft
        self.treasureDeviceLv1 = treasureDeviceLv1
        # {目标等级: 还差点数}，None 表示该从者没有这一级
        self.need = need or {}


def to_svt(d):
    """dict -> SvtData，统一入口，避免各处重复组装。"""
    return SvtData(d["id"], d["svtId"], d["mcLink"], d["bondPoint"],
                   d["bondLevel"], d["bondLeft"], d["treasureDeviceLv1"],
                   d.get("need"))


def sortData(items):
    svtList = [to_svt(d) for d in items]
    svtList.sort(key=lambda x: x.bondLeft)
    return svtList


def sortDatalv(items):
    svtList = [to_svt(d) for d in items]
    svtList.sort(key=lambda x: x.bondLevel)
    return svtList


def groupData(dataList):
    ltsg = groupby(dataList, key=lambda x: x.bondLevel)
    return ltsg


def row_of(svt):
    """一行要写的单元格：基本信息 + 各目标等级缺口。"""
    return [svt.id, svt.svtId, svt.mcLink, svt.bondPoint, svt.bondLevel,
            svt.bondLeft] + need_values(svt.need)


def data_open_excel(list0, list1, list2, list3, list4, list5):
    title = ['从者id', '从者编号', '名称', '羁绊点', '羁绊等级', '剩余羁绊点'] + need_columns()
    workbook = xw.Workbook('羁绊文件.xlsx')
    worksheet0 = workbook.add_worksheet("Cost0")
    worksheet1 = workbook.add_worksheet("Cost1")
    worksheet2 = workbook.add_worksheet('Cost2')
    worksheet3 = workbook.add_worksheet('Cost3')
    worksheet4 = workbook.add_worksheet('Cost4')
    worksheet5 = workbook.add_worksheet("Cost5")
    worksheet6 = workbook.add_worksheet("五宝or四宝")

    worksheet5.activate()
    for worksheet in (worksheet0, worksheet1, worksheet2, worksheet3,
                      worksheet4, worksheet5, worksheet6):
        worksheet.write_row('A1', title)  # 从A1单元格开始写入表头

    # 五星 cost 16
    svtList = sortData(list5)
    for j in range(len(svtList)):
        worksheet5.write_row('A' + str(j + 2), row_of(svtList[j]))

    # 五宝 / 四宝
    i = 2
    for j in range(len(svtList)):
        if svtList[j].treasureDeviceLv1 == 5:
            worksheet6.write_row('A' + str(i), row_of(svtList[j]))
            i += 1
    worksheet6.write_row('A' + str(i), ["四宝"])
    i += 1
    for j in range(len(svtList)):
        if svtList[j].treasureDeviceLv1 == 4:
            worksheet6.write_row('A' + str(i), row_of(svtList[j]))
            i += 1

    # 四星 cost 12 / 三星 cost 7 / 二星 cost 4 / 一星 cost 3 / cost 0
    for worksheet, data in ((worksheet4, list4), (worksheet3, list3),
                            (worksheet2, list2), (worksheet1, list1),
                            (worksheet0, list0)):
        svtList = sortData(data)
        for j in range(len(svtList)):
            worksheet.write_row('A' + str(j + 2), row_of(svtList[j]))

    workbook.close()
    print('羁绊文件已生成')


def write_data_to_excel(worksheet, svtList, i):
    svtListAfter = sortData([
        {"id": svt.id, "svtId": svt.svtId, "mcLink": svt.mcLink,
         "bondPoint": svt.bondPoint, "bondLevel": svt.bondLevel,
         "bondLeft": svt.bondLeft, "treasureDeviceLv1": svt.treasureDeviceLv1,
         "need": svt.need}
        for svt in svtList
    ])

    for svt in svtListAfter:
        worksheet.write_row('A' + str(i), row_of(svt))
        i += 1
    return i


def writeGroup(groupLevel, worksheet):
    i = 2  # 从第二行开始写入数据
    for key, group in groupLevel:
        worksheet.write_row('A' + str(i), ["羁绊等级" + str(key)])
        i += 1
        i = write_data_to_excel(worksheet, list(group), i)


def data_open_excel_lv(list0, list1, list2, list3, list4, list5):
    title = ['从者id', '从者编号', '名称', '羁绊点', '羁绊等级', '剩余羁绊点'] + need_columns()
    workbook = xw.Workbook('羁绊等级文件.xlsx')
    worksheet0 = workbook.add_worksheet("Cost0")
    worksheet1 = workbook.add_worksheet("Cost1")
    worksheet2 = workbook.add_worksheet('Cost2')
    worksheet3 = workbook.add_worksheet('Cost3')
    worksheet4 = workbook.add_worksheet('Cost4')
    worksheet5 = workbook.add_worksheet("Cost5")
    worksheet5.activate()
    for worksheet in (worksheet0, worksheet1, worksheet2, worksheet3,
                      worksheet4, worksheet5):
        worksheet.write_row('A1', title)  # 从A1单元格开始写入表头

    # 五星 cost 16 / 四星 cost 12 / 三星 cost 7 / 二星 cost 4 / 一星 cost 3 / cost 0
    for worksheet, data in ((worksheet5, list5), (worksheet4, list4),
                            (worksheet3, list3), (worksheet2, list2),
                            (worksheet1, list1), (worksheet0, list0)):
        writeGroup(groupData(sortDatalv(data)), worksheet)

    workbook.close()
    print('羁绊等级文件已生成')


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(f.read())


if __name__ == "__main__":
    for old in ("羁绊文件.xlsx", "羁绊等级文件.xlsx"):
        if os.path.exists(old):
            print(old + ' 过期文件已删除')
            os.remove(old)

    svt_data = load_json("bond_servant.json")
    svt_index = {x['idX']: x for x in svt_data}
    user_dic = load_json("result.json")

    collection = user_dic['cache']['replaced']['userSvtCollection']

    list0 = []
    list1 = []
    list2 = []
    list3 = []
    list4 = []
    list5 = []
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

        bond_list = svt['servantBondGrowthList']
        bond_left, need = bond_fields(bond_list, point, bond_point_level)
        tinydict = {
            "id": svt['idX'],
            "svtId": svt['collectionNo'],
            "mcLink": svt['mcLink'],
            "bondPoint": point,
            "bondLevel": bond_point_level,
            "bondLeft": bond_left,
            "treasureDeviceLv1": treasureDeviceLv1,
            "need": need,
        }

        # 根据 Cost 分类
        cost = svt['cost']
        if cost == 16:
            list5.append(tinydict)
        elif cost == 12:
            list4.append(tinydict)
        elif cost == 7:
            list3.append(tinydict)
        elif cost == 4:
            list2.append(tinydict)
        elif cost == 3:
            list1.append(tinydict)
        elif cost == 0:
            list0.append(tinydict)

    data_open_excel(list0, list1, list2, list3, list4, list5)
    data_open_excel_lv(list0, list1, list2, list3, list4, list5)
