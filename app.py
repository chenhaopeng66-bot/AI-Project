import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
import shutil
from datetime import datetime
from algorithms import RandomSampleAlgorithm, GreedySampleAlgorithm, GeneticSampleAlgorithm  # 新增遗传算法导入

# 全局变量：数据库路径、运行计数
DB_PATH = "sample_results.db"
RUN_COUNT = 1

# ---------------------- 数据库操作函数（和原网页版一致） ----------------------
def init_database():
    """创建数据库表"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS sample_groups
                 (
                     id INTEGER PRIMARY KEY AUTOINCREMENT,
                     run_id TEXT,
                     params TEXT,
                     sample_group TEXT,
                     create_time TEXT
                 )''')
    conn.commit()
    conn.close()

def save_to_database(subsets, m, n, k, j, s, algorithm_type="greedy"):
    """保存结果到数据库（新增算法类型标识）"""
    global RUN_COUNT
    init_database()
    # Run ID添加算法标识，便于区分不同算法结果
    run_id = f"{algorithm_type}-{m}-{n}-{k}-{j}-{s}-{RUN_COUNT}-{len(subsets)}"
    params = f"m={m},n={n},k={k},j={j},s={s},algorithm={algorithm_type}"
    create_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for subset in subsets:
        sample_group = ",".join(map(str, sorted(subset)))
        c.execute('''INSERT INTO sample_groups (run_id, params, sample_group, create_time)
                     VALUES (?, ?, ?, ?)''', (run_id, params, sample_group, create_time))
    conn.commit()
    conn.close()
    RUN_COUNT += 1
    return run_id

def view_results(run_id):
    """从数据库加载指定run_id的结果"""
    if not os.path.exists(DB_PATH):
        return None
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''SELECT params, sample_group, create_time
                 FROM sample_groups
                 WHERE run_id = ?''', (run_id,))
    rows = c.fetchall()
    conn.close()
    if not rows:
        return None
    return {
        "run_id": run_id,
        "params": rows[0][0],
        "create_time": rows[0][2],
        "subsets": [list(map(int, row[1].split(','))) for row in rows]
    }

def get_all_run_ids():
    """获取所有保存的run_id"""
    if not os.path.exists(DB_PATH):
        return []
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT DISTINCT run_id FROM sample_groups ORDER BY create_time DESC")
    run_ids = [row[0] for row in c.fetchall()]
    conn.close()
    return run_ids

def delete_all_results():
    """删除所有结果"""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        init_database()
    messagebox.showinfo("成功", "所有结果已删除！")

def export_db_file():
    """导出数据库文件"""
    if not os.path.exists(DB_PATH):
        messagebox.warning("警告", "暂无结果可导出！")
        return
    # 获取保存路径
    save_path = filedialog.asksaveasfilename(
        defaultextension=".db",
        filetypes=[("SQLite 数据库", "*.db"), ("所有文件", "*.*")],
        title="导出数据库文件"
    )
    if save_path:
        shutil.copy2(DB_PATH, save_path)
        messagebox.showinfo("成功", f"已导出到：{save_path}")

# ---------------------- UI 功能函数 ----------------------
def random_select_samples():
    """随机选择n样本"""
    try:
        # 获取参数
        m = int(entry_m.get())
        n = int(entry_n.get())
        k = int(entry_k.get())
        j = int(entry_j.get())
        s = int(entry_s.get())
        
        # 调用算法
        alg = RandomSampleAlgorithm(m, n, k, j, s)
        selected_samples = alg.select_n_samples()
        
        # 显示结果
        text_selected_samples.delete(1.0, tk.END)
        text_selected_samples.insert(tk.END, f"随机选中的{n}个样本：\n{selected_samples}")
        # 保存到全局变量，供生成子集使用
        global CURRENT_SAMPLES, CURRENT_PARAMS
        CURRENT_SAMPLES = selected_samples
        CURRENT_PARAMS = (m, n, k, j, s)
    except ValueError as e:
        messagebox.showerror("参数错误", str(e))

def manual_select_samples():
    """手动选择n样本"""
    try:
        # 获取参数
        m = int(entry_m.get())
        n = int(entry_n.get())
        k = int(entry_k.get())
        j = int(entry_j.get())
        s = int(entry_s.get())
        
        # 获取手动输入的样本
        manual_input = entry_manual.get().strip()
        if not manual_input:
            messagebox.warning("警告", "请输入手动选择的样本（逗号分隔）！")
            return
        manual_samples = list(map(int, manual_input.split(',')))
        
        # 调用算法
        alg = RandomSampleAlgorithm(m, n, k, j, s)
        selected_samples = alg.select_n_samples(manual_samples)
        
        # 显示结果
        text_selected_samples.delete(1.0, tk.END)
        text_selected_samples.insert(tk.END, f"手动选中的{n}个样本：\n{selected_samples}")
        # 保存到全局变量
        global CURRENT_SAMPLES, CURRENT_PARAMS
        CURRENT_SAMPLES = selected_samples
        CURRENT_PARAMS = (m, n, k, j, s)
    except ValueError as e:
        messagebox.showerror("输入错误", str(e))

def generate_optimal_subsets():
    """生成最优子集（支持贪心/遗传算法切换）"""
    try:
        if not CURRENT_SAMPLES:
            messagebox.warning("警告", "请先选择样本（随机/手动）！")
            return
        m, n, k, j, s = CURRENT_PARAMS
        
        # 获取选中的算法类型
        selected_alg = combobox_algorithm.get()
        if selected_alg == "贪心算法":
            alg = GreedySampleAlgorithm(m, n, k, j, s)
            alg_type = "greedy"
        elif selected_alg == "遗传算法":
            alg = GeneticSampleAlgorithm(m, n, k, j, s)
            alg_type = "genetic"
        else:
            messagebox.showerror("算法错误", "不支持的算法类型！")
            return
        
        alg.selected_n_samples = CURRENT_SAMPLES
        optimal_subsets = alg.generate_optimal_subsets()
        
        # 保存到数据库（带算法标识）
        run_id = save_to_database(optimal_subsets, m, n, k, j, s, alg_type)
        
        # 显示结果（增加算法类型提示）
        text_results.delete(1.0, tk.END)
        text_results.insert(tk.END, f"运行ID：{run_id}\n")
        text_results.insert(tk.END, f"使用算法：{selected_alg}\n")
        text_results.insert(tk.END, f"参数：m={m},n={n},k={k},j={j},s={s}\n")
        text_results.insert(tk.END, f"生成最优子集数量：{len(optimal_subsets)}\n")
        text_results.insert(tk.END, "最优子集列表：\n")
        for i, subset in enumerate(optimal_subsets, 1):
            text_results.insert(tk.END, f"{i}. {sorted(subset)}\n")
        
        # 更新Run ID下拉框
        update_run_id_combobox()
    except ValueError as e:
        messagebox.showerror("生成失败", str(e))

def view_selected_results():
    """查看选中的Run ID结果"""
    selected_run_id = combobox_run_id.get()
    if not selected_run_id:
        messagebox.warning("警告", "请选择一个Run ID！")
        return
    result = view_results(selected_run_id)
    if result:
        text_results.delete(1.0, tk.END)
        text_results.insert(tk.END, f"运行ID：{result['run_id']}\n")
        text_results.insert(tk.END, f"参数：{result['params']}\n")
        text_results.insert(tk.END, f"创建时间：{result['create_time']}\n")
        text_results.insert(tk.END, f"子集数量：{len(result['subsets'])}\n")
        text_results.insert(tk.END, "子集列表：\n")
        for i, subset in enumerate(result['subsets'], 1):
            text_results.insert(tk.END, f"{i}. {subset}\n")
    else:
        messagebox.warning("警告", "未找到该Run ID的结果！")

def update_run_id_combobox():
    """更新Run ID下拉框"""
    run_ids = get_all_run_ids()
    combobox_run_id['values'] = run_ids
    if run_ids:
        combobox_run_id.current(0)

# ---------------------- 初始化全局变量 ----------------------
CURRENT_SAMPLES = []
CURRENT_PARAMS = ()

# ---------------------- 构建UI界面 ----------------------
def main():
    # 初始化数据库
    init_database()
    
    # 创建主窗口
    root = tk.Tk()
    root.title("最优样本选择系统")
    root.geometry("800x700")  # 窗口大小
    root.resizable(True, True)
    
    # 全局变量：让子函数能访问控件
    global entry_m, entry_n, entry_k, entry_j, entry_s
    global entry_manual, text_selected_samples, text_results, combobox_run_id, combobox_algorithm
    
    # ========== 1. 参数输入区域 ==========
    frame_params = ttk.LabelFrame(root, text="参数输入", padding=10)
    frame_params.pack(fill=tk.X, padx=10, pady=5)
    
    # 网格布局：5列参数
    ttk.Label(frame_params, text="总样本数(m)：").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
    entry_m = ttk.Entry(frame_params, width=10)
    entry_m.grid(row=0, column=1, padx=5, pady=5)
    entry_m.insert(0, "45")  # 默认值
    
    ttk.Label(frame_params, text="中间样本数(n)：").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
    entry_n = ttk.Entry(frame_params, width=10)
    entry_n.grid(row=0, column=3, padx=5, pady=5)
    entry_n.insert(0, "8")  # 默认值
    
    ttk.Label(frame_params, text="目标子集大小(k)：").grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
    entry_k = ttk.Entry(frame_params, width=10)
    entry_k.grid(row=0, column=5, padx=5, pady=5)
    entry_k.insert(0, "6")  # 默认值
    
    ttk.Label(frame_params, text="参考大小(j)：").grid(row=0, column=6, padx=5, pady=5, sticky=tk.W)
    entry_j = ttk.Entry(frame_params, width=10)
    entry_j.grid(row=0, column=7, padx=5, pady=5)
    entry_j.insert(0, "5")  # 默认值
    
    ttk.Label(frame_params, text="必需样本数(s)：").grid(row=0, column=8, padx=5, pady=5, sticky=tk.W)
    entry_s = ttk.Entry(frame_params, width=10)
    entry_s.grid(row=0, column=9, padx=5, pady=5)
    entry_s.insert(0, "4")  # 默认值
    
    # ========== 2. 样本选择区域 ==========
    frame_sample = ttk.LabelFrame(root, text="样本选择", padding=10)
    frame_sample.pack(fill=tk.X, padx=10, pady=5)
    
    # 随机选择按钮
    btn_random = ttk.Button(frame_sample, text="随机选择n样本", command=random_select_samples)
    btn_random.pack(side=tk.LEFT, padx=5, pady=5)
    
    # 手动输入区域
    ttk.Label(frame_sample, text="手动输入样本(逗号分隔)：").pack(side=tk.LEFT, padx=5, pady=5)
    entry_manual = ttk.Entry(frame_sample, width=30)
    entry_manual.pack(side=tk.LEFT, padx=5, pady=5)
    btn_manual = ttk.Button(frame_sample, text="确认手动输入", command=manual_select_samples)
    btn_manual.pack(side=tk.LEFT, padx=5, pady=5)
    
    # 选中样本显示区域
    text_selected_samples = tk.Text(frame_sample, height=3, width=80)
    text_selected_samples.pack(fill=tk.X, padx=5, pady=5)
    text_selected_samples.insert(tk.END, "选中的样本将显示在这里...")
    
    # ========== 3. 功能按钮区域 ==========
    frame_functions = ttk.LabelFrame(root, text="功能操作", padding=10)
    frame_functions.pack(fill=tk.X, padx=10, pady=5)
    
    # 新增：算法选择下拉框
    ttk.Label(frame_functions, text="选择算法：").pack(side=tk.LEFT, padx=5, pady=5)
    combobox_algorithm = ttk.Combobox(
        frame_functions,
        values=["贪心算法", "遗传算法"],
        width=10,
        state="readonly"
    )
    combobox_algorithm.pack(side=tk.LEFT, padx=5, pady=5)
    combobox_algorithm.current(0)  # 默认选中贪心算法
    
    # 生成最优子集按钮
    btn_generate = ttk.Button(frame_functions, text="生成最优子集", command=generate_optimal_subsets)
    btn_generate.pack(side=tk.LEFT, padx=5, pady=5)
    
    # 查看结果下拉框
    ttk.Label(frame_functions, text="选择Run ID：").pack(side=tk.LEFT, padx=5, pady=5)
    combobox_run_id = ttk.Combobox(frame_functions, width=20)
    combobox_run_id.pack(side=tk.LEFT, padx=5, pady=5)
    update_run_id_combobox()  # 初始化下拉框
    
    btn_view = ttk.Button(frame_functions, text="查看结果", command=view_selected_results)
    btn_view.pack(side=tk.LEFT, padx=5, pady=5)
    
    # 删除/导出按钮
    btn_delete = ttk.Button(frame_functions, text="删除所有结果", command=delete_all_results)
    btn_delete.pack(side=tk.LEFT, padx=5, pady=5)
    
    btn_export = ttk.Button(frame_functions, text="导出数据库", command=export_db_file)
    btn_export.pack(side=tk.LEFT, padx=5, pady=5)
    
    # ========== 4. 结果显示区域 ==========
    frame_results = ttk.LabelFrame(root, text="结果显示", padding=10)
    frame_results.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    text_results = tk.Text(frame_results, wrap=tk.WORD)
    scrollbar = ttk.Scrollbar(frame_results, orient=tk.VERTICAL, command=text_results.yview)
    text_results.configure(yscrollcommand=scrollbar.set)
    
    text_results.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
    text_results.insert(tk.END, "结果将显示在这里...")
    
    # 启动主循环
    root.mainloop()

if __name__ == "__main__":
    main()