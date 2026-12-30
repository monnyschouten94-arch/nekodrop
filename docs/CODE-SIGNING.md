# Code signing policy / 代码签名政策

Free code signing provided by [SignPath.io](https://about.signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

nekodrop 的代码签名由 [SignPath.io](https://about.signpath.io/) 免费提供，证书由 [SignPath Foundation](https://signpath.org/) 签发。

## English

**Current status:** release installers are signed with SignPath's test certificate, which Windows does not trust yet, so SmartScreen may still warn. Releases switch to the SignPath Foundation certificate once it has been issued. Windows will then show **SignPath Foundation** as the publisher.

### What is signed

The installer `nekodrop-<version>-setup.exe` distributed via [GitHub Releases](https://github.com/zheznanohana/nekodrop/releases) and the official website [nekodrop.studiozhe.com](https://nekodrop.studiozhe.com/en/) — the only official download channels. It is built from this repository by [GitHub Actions](../.github/workflows/build.yml), which submits it to SignPath. SignPath holds the private key for the installer's certificate; it is never in the repository or on a maintainer's computer.

If Setup finds no supported AirDrop adapter, it selects LAN-only mode and skips the AirDrop driver and its signing certificate.

On the AirDrop path, Setup creates a separate certificate on your PC and adds it to the local machine's Trusted Root Certification Authorities and Trusted Publishers stores. Setup signs the register-proxy catalog and DLL. If the installer includes the WinUSB driver package, Setup also signs its catalog. Setup then deletes the private key. See the [user guide](USAGE.md).

See the [desktop proxy staging and removal test](REGPROXY-TEST.md).

### Team roles

- **Committers:** [@zheznanohana](https://github.com/zheznanohana), [@Futaoj](https://github.com/Futaoj)
- **Reviewer:** [@zheznanohana](https://github.com/zheznanohana). Pull requests from anyone else are reviewed before they are merged.
- **Approver:** [@zheznanohana](https://github.com/zheznanohana). Signing requests for the release certificate are approved by hand, one release at a time.

### Privacy policy

This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it. Every connection it can make, including the update check that is on by default and can be turned off, is listed in the [privacy policy](PRIVACY.md). Bundled third-party components are listed in the [credits](CREDITS.md).

### Report a problem

If an installer has an invalid signature or seems to have been tampered with, do not run it, and [open an issue](https://github.com/zheznanohana/nekodrop/issues).

## 中文

**目前状态：** 发布版安装包用的是 SignPath 的测试证书，Windows 还不信任它，所以 SmartScreen 仍可能提示。正式证书签发后，发布版会改用 SignPath Foundation 的证书，届时 Windows 显示的发布者是 **SignPath Foundation**。

### 签名的内容

[GitHub Releases](https://github.com/zheznanohana/nekodrop/releases) 与官方主页 [nekodrop.studiozhe.com](https://nekodrop.studiozhe.com/) 提供的安装包 `nekodrop-<版本>-setup.exe`，这两处为仅有的官方下载渠道。安装包由 [GitHub Actions](../.github/workflows/build.yml) 从本仓库构建，再提交给 SignPath 签名。安装包证书的私钥由 SignPath 保管，不在仓库里，也不在维护者的电脑上。

如果安装程序没有检测到受支持的 AirDrop 网卡，就会进入仅局域网共享模式，跳过 AirDrop 驱动程序的安装，也不会为该驱动程序创建签名证书。

安装 AirDrop 驱动程序时，安装程序会在你的电脑上单独生成一个证书，并将它添加到本地计算机的“受信任的根证书颁发机构”和“受信任的发布者”证书存储中。安装程序会为寄存器代理驱动程序的目录文件和 DLL 签名。如果安装包包含 WinUSB 驱动程序包，还会为该驱动程序包的目录文件签名。随后，安装程序会删除私钥。详见[使用指南](USAGE.zh-CN.md)。

参见[桌面版代理驱动程序的暂存和移除测试（英文）](REGPROXY-TEST.md)。

### 团队分工

- **提交者：** [@zheznanohana](https://github.com/zheznanohana)、[@Futaoj](https://github.com/Futaoj)
- **审核者：** [@zheznanohana](https://github.com/zheznanohana)。其他人的 Pull Request 都要先审核再合并。
- **签名批准者：** [@zheznanohana](https://github.com/zheznanohana)。使用正式证书的签名请求，每个版本都由人工批准。

### 隐私政策

除非用户（或安装、操作它的人）明确要求，nekodrop 不会把任何信息发送到其他联网系统。它可能建立的所有连接都列在[隐私说明](PRIVACY.md)里，包括默认开启、可以关闭的更新检查。打包的第三方组件见[致谢与代码来源](CREDITS.zh-CN.md)。

### 报告问题

如果安装包的签名无效，或者看起来被改动过，请不要运行，并[提交 issue](https://github.com/zheznanohana/nekodrop/issues)。
