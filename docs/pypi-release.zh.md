# 从 GitHub 发布 Pixiu 到 PyPI

Pixiu 使用 GitHub Actions 和 PyPI Trusted Publishing（OIDC）。只有在
[`publish-pypi.yml`](../.github/workflows/publish-pypi.yml) 所在的提交上发布正式 GitHub Release，
才会构建和上传。普通提交、仅推送标签、草稿和标记为 Pre-release 的版本不会上传。

## 一次性设置

1. 在 GitHub 的 `tradepython/pixiu` 仓库打开 **Settings → Environments**，创建名为
   `pypi` 的环境。建议仅允许匹配 `v*` 的标签部署；如果仓库支持环境审批，可设置必需审核人。
2. 用有项目管理权限的 PyPI 账户打开 `pixiu` 的 **Manage → Publishing**，添加 GitHub Trusted
   Publisher：Owner 为 `tradepython`，Repository 为 `pixiu`，Workflow 为 `publish-pypi.yml`，
   Environment 为 `pypi`。Workflow 只填文件名，环境名要和 GitHub 一致。
   参见 [PyPI 配置说明](https://docs.pypi.org/trusted-publishers/adding-a-publisher/)。
3. 将工作流纳入正式发布分支，新标签必须指向包含此工作流的提交。OIDC 上传不需要配置
   `PYPI_TOKEN` 或长期密钥；只有独立的上传任务有 `id-token: write` 权限。
   参见 [PyPI 上传说明](https://docs.pypi.org/trusted-publishers/using-a-publisher/)。

## 每次发布

1. 在 [PyPI 发布历史](https://pypi.org/project/pixiu/#history) 核对版本号。在
   [setup.py](../setup.py) 更新为未用过的版本，并更新 [CHANGES.md](../CHANGES.md)。
   不要用已发布过的 `0.191.0` 测试上传；PyPI 不允许复用已上传过的文件名，删除也不能重发。
   参见 [PyPI 文件复用规则](https://docs.pypi.org/publishing/troubleshooting/)。
2. 确认测试通过，发布提交包含源码以及 `pixiu/chart/templates/` 下的 HTML、布局、主题和语言文件。
   本机生成的报表、缓存、日志或凭证不要纳入发布提交。可在干净目录用以下命令预检，
   只构建和校验，不上传：

   ```bash
   python -m build
   python -m twine check --strict dist/*
   ```

   需要在用于预检的环境中安装 `build` 和 `twine`。避免使用含旧产物的 `dist/` 目录。
3. 把经验证的提交合入 `main`。在 GitHub **Releases → Draft a new release** 选择该提交，
   创建和包版本一致的标签（例如包版本 `0.191.1` 对应 `v0.191.1`），填写说明，
   再点 **Publish release**。不需要手动附加 wheel 或源码包。
4. 到 **Actions → Publish Pixiu to PyPI** 查看运行结果。如果配置了环境审批，确认构建产物后
   批准 `pypi` 部署。成功后到 PyPI 对照版本号以及 wheel 和源码包两个文件。

## 常见失败

| 现象 | 检查项 |
| --- | --- |
| 没有工作流运行 | 是不是只推了标签、Release 仍是草稿，或标签指向的提交不包含工作流。参见 [GitHub Release 事件](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#release)。 |
| 标签和包版本不匹配 | 核对标签与该提交的 `setup.py`；例如 `v0.191.1` 不是 `0.191.0` 的发布标签。 |
| 缺少报表资源 | 检查模板、主题和语言文件是否已被 Git 跟踪，以及是否被 [MANIFEST.in](../MANIFEST.in) 收入发行包。 |
| PyPI OIDC 认证失败 | 核对 PyPI 上的 Owner、Repository、Workflow、Environment 与 GitHub 的实际配置。 |
| 上传提示文件已存在 | 先核对 PyPI 上是否已有完整发布。不要删除现有文件或反复上传同名文件；发布修正时使用新版本。 |
