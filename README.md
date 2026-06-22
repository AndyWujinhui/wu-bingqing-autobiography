# 伍兵清自传：我的一生

这是根据 `伍兵清自传-我的一生 20240707 Final.pdf` 生成的静态 HTML 传记页面。

## 本地生成

```powershell
python .\build_autobiography_html.py
```

生成结果：

- `index.html`：公开访问入口页面
- `assets/`：从原 PDF 提取的影像资料

## 发布

该目录可直接作为 GitHub Pages 静态站点发布。推荐将 `index.html`、`assets/`、`.nojekyll` 和本说明文件发布到 Pages 分支或独立 public 仓库。