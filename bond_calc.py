# -*- coding: utf-8 -*-
"""羁绊点数计算公共部分，bond.py 与 class_bond.py 共用，避免两处各写一份逻辑。"""

# 需要统计的目标羁绊等级，改这里即可增减表格列
TARGET_LEVELS = (9, 10, 15, 16)

# 目标等级对该从者不存在时的占位（如所罗门只有 5 级、兽阶没有羁绊数据）
NOT_APPLICABLE = "-"


def need_points(bond_list, point, level):
    """从当前累计点数 point 升到 level 级还需要多少羁绊点。

    bond_list 即 servantBondGrowthList，第 i 项是「升到 i+1 级的累计点数」，
    所以到 level 级所需的总点数就是 bond_list[level-1]["bondPoint"]，不用累加。
    已达标返回 0；该从者没有这一级返回 None。
    """
    if level < 1 or level - 1 >= len(bond_list):
        return None
    return max(0, int(bond_list[level - 1]["bondPoint"]) - point)


def need_table(bond_list, point):
    """返回 {目标等级: 还差点数}。"""
    return {level: need_points(bond_list, point, level) for level in TARGET_LEVELS}


def need_columns():
    """表头：距9绊 / 距10绊 / 距15绊。"""
    return ["距%s绊" % level for level in TARGET_LEVELS]


def need_values(need):
    """按列顺序取单元格值，None 写成 '-'。"""
    return [NOT_APPLICABLE if need.get(level) is None else need[level]
            for level in TARGET_LEVELS]


def bond_fields(bond_list, point, level):
    """返回 (剩余羁绊点[到下一级], {目标等级: 还差点数})。

    已满级（level 超出表长）时剩余点数记 0，目标等级同理。
    """
    if level >= len(bond_list):
        left = 0
    else:
        left = int(bond_list[level]["bondPoint"]) - point
    return left, need_table(bond_list, point)
