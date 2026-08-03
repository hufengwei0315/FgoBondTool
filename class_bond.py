#  pip3 install xlsxwriter
import json
import os
import xlsxwriter as xw
from itertools import groupby
from collections import defaultdict

# ----------------------------
# 定义从者羁绊信息的数据类
# ----------------------------
class SvtData:
    def __init__(self,id,svtId,mcLink,bondPoint,bondLevel,bondLeft,treasureDeviceLv1,cost):
        self.id = id
        self.svtId = svtId
        self.mcLink = mcLink
        self.bondPoint = bondPoint
        self.bondLevel= bondLevel
        self.bondLeft = bondLeft
        self.treasureDeviceLv1 = treasureDeviceLv1
        self.cost = cost

# ----------------------------
# 按羁绊剩余点数排序
# ----------------------------
def sortData(list):
    svtList = []
    for j in range(len(list)):
        svtList.append(SvtData(list[j]["id"], list[j]["svtId"], list[j]["mcLink"],list[j]["bondPoint"],list[j]["bondLevel"],list[j]["bondLeft"],list[j]["treasureDeviceLv1"] ,list[j]["cost"]))
    svtList.sort(key=lambda x: x.bondLeft)
    return svtList;

# ----------------------------
# 按羁绊等级排序
# ----------------------------
def sortDatalv(list):
    svtList = []
    for j in range(len(list)):
        svtList.append(SvtData(list[j]["id"], list[j]["svtId"], list[j]["mcLink"],list[j]["bondPoint"],list[j]["bondLevel"],list[j]["bondLeft"],list[j]["treasureDeviceLv1"] ,list[j]["cost"]))
    svtList.sort(key=lambda x: x.bondLevel)
    return svtList;

# ----------------------------
# 按羁绊等级分组
# ----------------------------
def groupData(dataList):
    ltsg = groupby(dataList,key= lambda x:x.bondLevel)
    return ltsg

# ----------------------------
# 将数据写入 Excel 表格（单个羁绊等级分组）
# ----------------------------
def write_data_to_excel(worksheet,svtList,i):
    dataList = [
        {
            "id": svt.id,
            "svtId": svt.svtId,
            "mcLink": svt.mcLink,
            "bondPoint": svt.bondPoint,
            "bondLevel": svt.bondLevel,
            "bondLeft": svt.bondLeft,
            "treasureDeviceLv1": svt.treasureDeviceLv1,
            "cost": svt.cost
        }
        for svt in svtList
    ]
    # 按剩余羁绊点排序
    svtListAfter = sortData(dataList)

# 写入每一行
    for svt in svtListAfter:
        insertData = [
            svt.id, svt.svtId, svt.mcLink,
            svt.bondPoint, svt.bondLevel,
            svt.bondLeft, svt.cost
        ]
        worksheet.write_row(f"A{i}", insertData)
        i += 1
    return i

# ----------------------------
# 写入 Excel 的每个职阶工作表
# ----------------------------
def writeClassData(data_list,workbook,name):
    title = ['从者id', '从者编号', '名称','羁绊点','羁绊等级','剩余羁绊点','Cost']  # 设置表头
    worksheet0 = workbook.add_worksheet(name)
    worksheet0.write_row('A1', title)  # 从A1单元格开始写入表头
    svtList = sortDatalv(data_list)
    groupLevel = groupData(svtList) 
    writeGroup(groupLevel,worksheet0,workbook)

# ----------------------------
# 按等级分组并写入 Excel
# ----------------------------
def writeGroup(groupLevel,worksheet,workbook):
    i = 2  # 从第二行开始写入数据
    title_format = workbook.add_format({
        'bold': True,              # 加粗
        'align': 'center',         # 水平居中
        'valign': 'vcenter',       # 垂直居中
        'bg_color': '#DDDDDD',     # 背景浅灰
        'border': 1,               # 边框
    })
    for key,group in groupLevel:
       insertData = ["羁绊等级"+str(key)]
       row = 'A' + str(i)
       worksheet.write_row(row, insertData,title_format)
       i +=1
       i = write_data_to_excel(worksheet,list(group),i)

# ----------------------------
# 主函数：按职阶分类并生成 Excel
# ----------------------------
def data_open_excel_lv(list0):
    workbook = xw.Workbook('职阶羁绊文件.xlsx') 
    grouped = defaultdict(list)
    for item in list0:
        _id = str(item["id"]) 
        group_key =_id[:-4] if len(_id) > 4 else _id  # 取第一个字符
        class_group= ""
        if group_key == "10":
            class_group = "Saber"
        if group_key == "20":
            class_group = "Archer"
        if group_key == "30":
            class_group = "Lancer"
        if group_key == "40":
            class_group = "Rider"
        if group_key == "50":
            class_group = "Caster"
        if group_key == "60":
            class_group = "Assassin"
        if group_key == "70":
            class_group = "Berserker"
        if group_key == "80" or group_key == "90" or group_key == "110"or group_key == "230" :
            class_group = "Extra1"
        if group_key == "100" or group_key == "250" or group_key == "280" or group_key == "330" or group_key == "400" :
            class_group = "Extra2"        
        grouped[class_group].append(item)        
      
    for key, group_items in grouped.items():
        #print(f"分组 {key}:")
        writeClassData(group_items,workbook,key)

    workbook.close()
    print('✅ 职阶羁绊文件已生成')    




if(os.path.exists("职阶羁绊文件.xlsx")):
    print('✅职阶羁绊文件过期文件已删除')
    os.remove("职阶羁绊文件.xlsx")

file_name  = "bond_servant.json"
object = open(file_name,encoding="utf-8")

try:
    all_the_text = object.read()  #结果为str类型
    svt_data = json.loads(all_the_text);
finally:
    object.close()

user_data_path = "result.json" 
user_file_object = open(user_data_path,encoding="utf-8")

try:
    user_data_text = user_file_object.read()  #结果为str类型
finally:
    object.close()

user_dic = json.loads(user_data_text)
collection = user_dic['cache']['replaced']['userSvtCollection']
#print(collection)
#print (type(collection))

# ----------------------------
# 生成从者数据集合
# ----------------------------
totalList = []
for key in range (len(collection)):
    bond_point_level = int(collection[key]['friendshipRank'])
    point  = int (collection[key]['friendship'])
    point_str = collection[key]['friendship']
    svt_id = int(collection[key]['svtId'])
    treasureDeviceLv1 = int(collection[key]['treasureDeviceLv1'])
    if ( bond_point_level >= 0):
      #print (collection[key]['svtId'] +':'+point_str)
      #print(bond_point_level)
      for key2 in range (len(svt_data)):
        idX = svt_data[key2]['idX']
        status = int(collection[key]['status'])
        if(idX == svt_id and status == 2):
           bond_list = svt_data[key2]['servantBondGrowthList']
           for key3 in range (len (bond_list)):
            svt_bond_level = int(bond_list[key3]['level']) - 1
            if(svt_bond_level == bond_point_level):
                left_value = bond_list[key3]['bondPoint'] - point
                #print('svt'+svt_data[key2]['mcLink'] +' id:'+str(idX) +' left point:'+str(left_value) + ' bond_level:' + str(bond_point_level))
                if(svt_data[key2]['cost']==16):
                    # [data[j]["id"], data[j]["svtId"], data[j]["mcLink"],data[j]["bondPoint"],data[j]["bondLevel"],data[j]["bondLeft"]]
                    tinydict ={"id":idX,"svtId":svt_data[key2]['collectionNo'],"mcLink":svt_data[key2]['mcLink'],"bondPoint":point,"bondLevel":svt_bond_level,"bondLeft":left_value,"treasureDeviceLv1":treasureDeviceLv1,"cost":16}
                    totalList.append(tinydict)
                if(svt_data[key2]['cost']==12):
                    # [data[j]["id"], data[j]["svtId"], data[j]["mcLink"],data[j]["bondPoint"],data[j]["bondLevel"],data[j]["bondLeft"]]
                    tinydict ={"id":idX,"svtId":svt_data[key2]['collectionNo'],"mcLink":svt_data[key2]['mcLink'],"bondPoint":point,"bondLevel":svt_bond_level,"bondLeft":left_value,"treasureDeviceLv1":treasureDeviceLv1,"cost":12}
                    totalList.append(tinydict)
                if(svt_data[key2]['cost']==7):
                    # [data[j]["id"], data[j]["svtId"], data[j]["mcLink"],data[j]["bondPoint"],data[j]["bondLevel"],data[j]["bondLeft"]]
                    tinydict ={"id":idX,"svtId":svt_data[key2]['collectionNo'],"mcLink":svt_data[key2]['mcLink'],"bondPoint":point,"bondLevel":svt_bond_level,"bondLeft":left_value,"treasureDeviceLv1":treasureDeviceLv1,"cost":7}
                    totalList.append(tinydict)
                if(svt_data[key2]['cost']==4):
                    # [data[j]["id"], data[j]["svtId"], data[j]["mcLink"],data[j]["bondPoint"],data[j]["bondLevel"],data[j]["bondLeft"]]
                    tinydict ={"id":idX,"svtId":svt_data[key2]['collectionNo'],"mcLink":svt_data[key2]['mcLink'],"bondPoint":point,"bondLevel":svt_bond_level,"bondLeft":left_value,"treasureDeviceLv1":treasureDeviceLv1,"cost":4}
                    totalList.append(tinydict)
                if(svt_data[key2]['cost']==3):
                    # [data[j]["id"], data[j]["svtId"], data[j]["mcLink"],data[j]["bondPoint"],data[j]["bondLevel"],data[j]["bondLeft"]]
                    tinydict ={"id":idX,"svtId":svt_data[key2]['collectionNo'],"mcLink":svt_data[key2]['mcLink'],"bondPoint":point,"bondLevel":svt_bond_level,"bondLeft":left_value,"treasureDeviceLv1":treasureDeviceLv1,"cost":3}
                    totalList.append(tinydict)
                if(svt_data[key2]['cost']==0):
                    # [data[j]["id"], data[j]["svtId"], data[j]["mcLink"],data[j]["bondPoint"],data[j]["bondLevel"],data[j]["bondLeft"]]
                    tinydict ={"id":idX,"svtId":svt_data[key2]['collectionNo'],"mcLink":svt_data[key2]['mcLink'],"bondPoint":point,"bondLevel":svt_bond_level,"bondLeft":left_value,"treasureDeviceLv1":treasureDeviceLv1,"cost":0}
                    totalList.append(tinydict)

#print(len(totalList))
data_open_excel_lv(totalList)

