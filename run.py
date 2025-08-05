import os
import json
import subprocess
import sys
from datetime import datetime, timedelta
import pandas as pd
import shutil

# ==== 配置多个 user_id 和时间范围 ====
userid_list_file = "userid_list.txt"    # 加入你想爬的所有微博 ID
start_date = datetime(2015, 1, 1)
end_date = datetime(2015, 12, 31)
step_days = 10

# ==== 基础路径 ====
base_config_path = "base_config.json"
temp_config_dir = "temp_configs"
os.makedirs(temp_config_dir, exist_ok=True)

with open(userid_list_file, "r", encoding="utf-8") as f:
    user_ids = [line.strip() for line in f if line.strip()]

# ==== 主循环：每个 user_id ====
for user_id in user_ids:
    print(f"\n📌 当前账号：{user_id}")
    weibo_output_dir = os.path.join("weibo", user_id)  # 默认输出路径
    final_csv_path = os.path.join(weibo_output_dir, f"{user_id}_2015_full.csv")
    os.makedirs(weibo_output_dir, exist_ok=True)

    current = start_date
    all_csv_files = []

    while current <= end_date:
        since = current.strftime("%Y-%m-%d")
        until = min(current + timedelta(days=step_days - 1), end_date).strftime("%Y-%m-%d")

        # 加载配置文件并修改时间区间与账号
        with open(base_config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        config["user_id_list"] = [user_id]
        config["since_date"] = since
        config["end_date"] = until

        # 保存临时 config
        config_name = f"{user_id}_{since}_{until}.json"
        config_path = os.path.join(temp_config_dir, config_name)
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)

        print(f"🚀 正在爬取：{since} 到 {until}")
        subprocess.run(["python", "-m", "weibo_spider", f"--config_path={config_path}"])

        # 爬虫输出路径
        raw_csv_path = os.path.join(weibo_output_dir, f"{user_id}.csv")
        if os.path.exists(raw_csv_path):
            temp_csv = os.path.join(weibo_output_dir, f"{user_id}_{since}_{until}.csv")
            shutil.move(raw_csv_path, temp_csv)
            all_csv_files.append(temp_csv)
        else:
            print(f"⚠️ 没有找到输出文件：{raw_csv_path}，该段可能爬取失败")
            sys.exit()

        current += timedelta(days=step_days)

    # ==== 合并所有CSV ====
    #print(f"\n📦 [{user_id}] 开始合并所有CSV文件...")
    #df_list = [pd.read_csv(f) for f in all_csv_files if os.path.exists(f)]
    #if df_list:
    #    df_all = pd.concat(df_list).drop_duplicates().sort_values(by="发布时间", ignore_index=True)
    #    df_all.to_csv(final_csv_path, index=False, encoding="utf-8-sig")
    #    print(f"\n✅ [{user_id}] 合并完成，保存至：{final_csv_path}")
    #else:
    #    print(f"❌ [{user_id}] 没抓到任何CSV，检查cookie或网络问题")
