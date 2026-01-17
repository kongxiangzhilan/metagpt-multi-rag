from metagpt.software_company import generate_repo

# 生成 2048 游戏项目
repo = generate_repo("Create a 2048 game")
# 打印项目结构
print(repo)