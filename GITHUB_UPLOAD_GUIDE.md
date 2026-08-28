# 把这份 Skill 发布到 GitHub（零基础图文教程）

> 本文件夹已经是一个**本地 git 仓库**（已初始化、已提交）。你只需要把它"推"到 GitHub 上，别人就能看到了。

**开始前你需要**：

- 一个 GitHub 账号（没有就去 https://github.com/signup 注册，免费）
- 能上网的电脑（就是你眼前这台）

下面三条路，**任选一条**。推荐走第 1 条（最简单，不用记命令）。

---

## 方式一（推荐）：GitHub Desktop 图形客户端

> 不用记任何命令，全程点鼠标。最适合第一次用 GitHub 的人。

### 第 1 步：下载安装 GitHub Desktop

1. 打开 https://desktop.github.com/
2. 点 **Download for Windows**，下载后双击安装（一路"下一步"即可）

### 第 2 步：登录

1. 打开 GitHub Desktop
2. 点 **Sign in to GitHub.com**，浏览器会打开授权页，点 **Authorize** 完成登录

### 第 3 步：把这个文件夹添加为本地仓库

1. 菜单 **File → Add local repository…**（或 **Add Local Repository** 按钮）
2. 在路径框里粘贴本文件夹的完整路径：
   ```
   F:\SteamLibrary\steamapps\common\Sid Meier's Civilization VI\civ6-mod-making-kit
   ```
3. 点 **Add Repository**。软件会识别出这是一个已存在的 git 仓库，并显示你之前已经提交好的文件。

### 第 4 步：发布到 GitHub

1. 点窗口右上角的 **Publish repository**（蓝色按钮）
2. **Name** 填仓库名，例如：`civ6-mod-making-kit`
3. **Description** 填一句简介，例如：`文明6 Mod 制作 Skill：方法论、知识库与工具脚本`
4. **Keep this code private** 不要勾选（我们要公开分享）
5. 点 **Publish repository** —— 完成！🎉

发布后会自动打开你的仓库页面：`https://github.com/你的用户名/civ6-mod-making-kit`

### 以后怎么更新？

每次修改完文件后，打开 GitHub Desktop：

1. 左侧会列出所有改动文件
2. 底部 **Summary** 里写一句说明（如"新增第X章"）
3. 点 **Commit to main**
4. 点右上角 **Push origin**（把本地提交推送到 GitHub）

---

## 方式二：网页直接上传（不想装任何软件）

> 不用装任何东西，但每次更新都要重复上传。

### 第 1 步：在 GitHub 网页上建空仓库

1. 登录 GitHub，点右上角 **+** → **New repository**
2. **Repository name** 填：`civ6-mod-making-kit`
3. 下面 **不要** 勾选任何选项（不要勾 "Add a README file" 等）
4. 点 **Create repository**

### 第 2 步：上传文件

1. 在仓库页面点 **Add file → Upload files**
2. 把本文件夹里的这些**子项**拖进去（按 `Ctrl` 多选后拖拽）：
   - `SKILL.md`
   - `README.md`
   - `LICENSE`
   - `DISCLAIMER.md`
   - `docs/` 整个文件夹
   - `references/` 整个文件夹
   - `scripts/` 整个文件夹
   - ⚠️ **不要上传 `.git` 文件夹**（它是隐藏的本地版本记录，网页上不需要它）
3. 页面底部 Commit changes → 点 **Commit changes**

完成！

---

## 方式三：命令行（进阶，适合以后想学 Git 的人）

本文件夹已经初始化并提交过了，你只需要：

```bash
cd "F:\SteamLibrary\steamapps\common\Sid Meier's Civilization VI\civ6-mod-making-kit"

# 1. 先到 GitHub 网页建一个空仓库（见方式二第 1 步）
# 2. 把本地仓库关联到远程（换成你自己的用户名和仓库名）：
git remote add origin https://github.com/你的用户名/civ6-mod-making-kit.git

# 3. 推上去（第一次会让你登录，浏览器弹窗确认即可）：
git branch -M main
git push -u origin main
```

> 如果提示没有 Git，去 https://git-scm.com/downloads 安装"Git for Windows"。

---

## 常见问题

**Q：GitHub 上看到的作者是谁？**
A：这个仓库本地提交的作者已设为「月晓雪」。GitHub 页面显示的贡献者以你**登录账号**为准；LICENSE 和 README 里的版权署名是「月晓雪」，与你账号无关。

**Q：上传后别人能下载吗？**
A：能。任何人打开仓库页面都能查看和下载。想让他们一键复制到自己电脑，可以用 **Code → Download ZIP**。

**Q：以后想改内容，忘了怎么更新怎么办？**
A：打开这份教程看"以后怎么更新"那一节。核心就三步：改文件 → GitHub Desktop 里 Commit → Push。

**Q：担心有人拿我的东西商用？**
A：本仓库用 **MIT 许可证**（见 LICENSE），允许任何人自由使用和修改，只要保留版权声明。如果你不想被别人商用，以后可以把 LICENSE 换成 "CC BY-NC"（知识共享-非商用），修改 LICENSE 文件重新提交即可。

**Q：发现参考了某个创意工坊 mod 的内容，原作者有意见怎么办？**
A：DISCLAIMER.md 里已经写明"如有冒犯请联系我"。真遇到这种情况，可以删除相关内容、更新 README 致谢，重新提交即可。

---

祝你发布顺利！有任何一步卡住，把报错或截图发给我，我帮你处理。
