import streamlit as st
from datetime import date
import json

st.title("期限と優先順位付きTODOアプリ")

def priority_colored(priority):
    color_map = {
        "高": "red",
        "中": "green",
        "低": "blue"
    }
    color = color_map.get(priority, "black")
    return f"<span style='color:{color}; font-weight:bold;'>{priority}</span>"

# 初期化
if "tasks" not in st.session_state:
    st.session_state.tasks = []
if "loaded_from_file" not in st.session_state:
    st.session_state.loaded_from_file = False

# ファイルアップローダー
uploaded_file = st.file_uploader("JSONファイルをアップロードして読み込み", type=["json"])

if uploaded_file is not None and not st.session_state.loaded_from_file:
    try:
        json_bytes = uploaded_file.read()
        tasks = json.loads(json_bytes)
        for t in tasks:
            if "deadline" in t:
                t["deadline"] = date.fromisoformat(t["deadline"])
        st.session_state.tasks = tasks
        st.session_state.loaded_from_file = True
        st.success("JSONファイルからタスクを読み込みました！")
    except Exception as e:
        st.error(f"ファイル読み込みに失敗しました: {e}")

# タスク追加フォーム
with st.form("task_form", clear_on_submit=True):
    task_name = st.text_input("タスク名")
    task_deadline = st.date_input("期限", min_value=date.today())
    task_priority = st.selectbox("優先順位", ["高", "中", "低"])
    submitted = st.form_submit_button("タスク追加")

if submitted:
    if task_name.strip() == "":
        st.warning("タスク名を入力してください")
    else:
        st.session_state.tasks.append({
            "name": task_name,
            "deadline": task_deadline,
            "priority": task_priority,
            "completed": False
        })
        st.success("タスクを追加しました！")

# タスク表示
if st.session_state.tasks:
    tasks_sorted = sorted(st.session_state.tasks, key=lambda x: x["deadline"])

    with st.expander("未完了タスク", expanded=True):
        st.write("期限順にソートしています。")
        for i, task in enumerate(tasks_sorted):
            if not task["completed"]:
                cols = st.columns([4, 2, 2, 1])
                cols[0].markdown(f"**{task['name']}**")
                cols[1].write(task["deadline"].strftime("%Y-%m-%d"))
                cols[2].markdown(priority_colored(task["priority"]), unsafe_allow_html=True)
                completed = cols[3].checkbox("", key=f"chk_{i}_incomplete")
                if completed:
                    st.session_state.tasks[i]["completed"] = True
                    st.rerun()

    with st.expander("完了済みタスク"):
        for i, task in enumerate(tasks_sorted):
            if task["completed"]:
                cols = st.columns([4, 2, 2, 1])
                cols[0].markdown(f"<span style='color:gray; text-decoration:line-through;'>{task['name']}</span>", unsafe_allow_html=True)
                cols[1].write(task["deadline"].strftime("%Y-%m-%d"))
                cols[2].markdown(priority_colored(task["priority"]), unsafe_allow_html=True)
                undone = cols[3].checkbox("", key=f"chk_{i}_complete", value=True)
                if not undone:
                    st.session_state.tasks[i]["completed"] = False
                    st.rerun()
else:
    st.info("まだタスクがありません。上のフォームから追加してください。")

# JSONファイルとしてダウンロード用に変換
def get_tasks_json_bytes():
    tasks_serializable = []
    for t in st.session_state.tasks:
        tasks_serializable.append({
            "name": t["name"],
            "deadline": t["deadline"].isoformat() if isinstance(t["deadline"], date) else t["deadline"],
            "priority": t["priority"],
            "completed": t["completed"]
        })
    json_str = json.dumps(tasks_serializable, ensure_ascii=False, indent=2)
    return json_str.encode("utf-8")

st.markdown("---")
st.subheader("タスクの保存・アップ")

# ダウンロードボタン
st.download_button(
    label="タスクのダウンロード",
    data=get_tasks_json_bytes(),
    file_name="todo_tasks.json",
    mime="application/json"
)
