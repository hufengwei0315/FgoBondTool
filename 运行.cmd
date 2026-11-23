@echo off
chcp 65001

pip3 install xlsxwriter

pip install openpyxl -i https://pypi.tuna.tsinghua.edu.cn/simple/ --trusted-host pypi.tuna.tsinghua.edu.cn  
pip install requests -i https://pypi.tuna.tsinghua.edu.cn/simple/ --trusted-host pypi.tuna.tsinghua.edu.cn  

echo 开始执行羁绊生成脚本
python .\bond.py
python .\class_bond.py

echo 开始执行素材脚本
python .\item_collect.py

pause