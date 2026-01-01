import streamlit as st
import pandas as pd


def to_alphabet(binary_str):
    chars = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
    res = []
    for i, bit in enumerate(binary_str):
        if bit == '1':
            res.append(chars[i])
        elif bit == '0':
            res.append(chars[i] + "'")
    return "".join(res)

# Quine-McCluskey 核心
def get_pi(num_vars, minterms, dont_cares):
    all_terms = set(minterms) | set(dont_cares)
    groups = {}
    for m in all_terms:
        binary = bin(m)[2:].zfill(num_vars)
        ones = binary.count('1')
        groups.setdefault(ones, set()).add(binary)

    pi_set = set()
    while groups:
        new_groups = {}
        merged = set()
        keys = sorted(groups.keys())
        for i in range(len(keys) - 1):
            for t1 in groups[keys[i]]:
                for t2 in groups[keys[i+1]]:
                    diffs = [j for j in range(num_vars) if t1[j] != t2[j]]
                    if len(diffs) == 1:
                        pos = diffs[0]
                        combined = list(t1); combined[pos] = '-'
                        new_groups.setdefault(keys[i], set()).add("".join(combined))
                        merged.add(t1); merged.add(t2)
        for key in groups:
            for t in groups[key]:
                if t not in merged: pi_set.add(t)
        groups = new_groups
    return sorted(list(pi_set))

# --- UI ---
st.set_page_config(page_title="QM Solver Pro", layout="wide")

st.title(" Quine-McCluskey Method 數位邏輯求解器")
st.markdown("---")

# 輸入區
with st.sidebar:
    st.header(" 輸入設定")
    n_vars = st.number_input("變數數量 (a, b, c, d...)", min_value=1, max_value=8, value=4)
    mt_input = st.text_area("Minterms (Σm)", "0,1,2,5,6,7,8,9,10,14", help="請用逗號隔開數字")
    dc_input = st.text_area("Don't Cares (Σd)", "", help="選填，無則留空")
    calculate = st.button(" 開始分析", use_container_width=True)

if calculate:
    try:
        mt = [int(x.strip()) for x in mt_input.split(",") if x.strip()]
        dc = [int(x.strip()) for x in dc_input.split(",") if x.strip()]
        
        # 執行計算
        raw_pis = get_pi(n_vars, mt, dc)
        
        # 顯示結果區
        st.subheader(" 求解結果：Prime Implicants")
        
        # 建立表達式列表
        expressions = [to_alphabet(p) for p in raw_pis]
        
        # 顯示表達式
        st.info(f"**Expression List:** ({', '.join(expressions)})")
        
        # 製作視覺化表格 (PI Chart)
        st.subheader("Prime Implicant Chart ")
        chart_data = []
        for i, pi in enumerate(raw_pis):
            # 每一列包含：字母表達式、二進制、以及對應各個 Minterm 的涵蓋情況
            row = {
                "Expression": expressions[i],
                "Binary Form": pi
            }
            for m in mt:
                binary_m = bin(m)[2:].zfill(n_vars)
                is_covered = all(pi[j] == '-' or pi[j] == binary_m[j] for j in range(n_vars))
                row[f"m{m}"] = "●" if is_covered else ""
            chart_data.append(row)
            
        df = pd.DataFrame(chart_data)
        st.table(df) # 顯示靜態表格
        
        st.success(" 分析完成")

    except ValueError:
        st.error(" 輸入格式有誤，請確保只輸入數字與逗號。")
    except Exception as e:
        st.error(f" 發生未知錯誤: {e}")
else:
    st.write(" 請在左側輸入資料並按下按鈕開始。")