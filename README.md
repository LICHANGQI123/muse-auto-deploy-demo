# 自动部署练习站

纯静态站 + GitHub Actions 自动部署到 GitHub Pages。改 `content.md` 推上去，网站自动更新。

## 文件

- `content.md` — 页面内容源，改内容只改它
- `build.py` — 零依赖构建脚本，Markdown 转 `dist/index.html` 和 `dist/404.html`
- `preflight.py` — 上线前自检：文件齐全、工作流权限/触发/上传路径正确、内容非空、无私人内容混入
- `.github/workflows/deploy-pages.yml` — 部署流水线：push 到 main 触发，构建后发布

## 本地验证

```bash
python3 build.py
python3 preflight.py
python3 -m http.server 8000 --directory dist
# 打开 http://localhost:8000 看效果
```

## 真上线（需要仓库主人授权后操作）

1. 在 GitHub 新建一个**公开**仓库（免费版 Pages 只支持公开仓库，站点本身也公开）。
2. 把本目录全部文件推到仓库 `main` 分支。
3. 仓库 Settings → Pages → Build and deployment → Source 选 **GitHub Actions**（一次性，漏了会报 Get Pages site failed）。
4. 到 Actions 页看部署跑完，访问 `https://<用户名>.github.io/<仓库名>/` 验证。
5. 以后改 `content.md` 再 push，自动重新部署；想回滚就 revert 那次提交再 push。

## 边界

- 公开站：不要放小说全文、大尺度内容、私人资料、账号信息。
- 适合：产品展示页、工具说明页、公开项目主页。
