# Shadowsocks Android with built-in simple-obfs

保留上游手机端界面，直接启动 APK 内置的 obfs-local。仅构建 arm64-v8a 调试包。无需单独安装 simple-obfs。该版本尚未通过真机测试。

## 构建

在 [Actions](../../actions/workflows/build.yml) 选择 Run workflow。修改 build.sh、embedded.patch 或工作流也会触发构建。成功后从运行页面下载 arm64-debug，解压得到 APK。日志末尾提供 SHA-256。脚本检查两个代理程序和 tun2socks 的 ARM64 ELF 文件、动态加载器及 APK 签名。

工作流使用 Temurin 21，移除临时上游副本中的 Gradle daemon 厂商限制。Android SDK、NDK 和 Rust 目标版本见工作流。build.sh 在新目录中检出固定提交和递归子模块，应用 embedded.patch，并将原生可执行文件放入 mobile 的 jniLibs。

- [Shadowsocks Android](https://github.com/shadowsocks/shadowsocks-android/tree/ae28fd91931fe4d2d5aab044de9ceaf9ed07ad56)
- [simple-obfs Android](https://github.com/shadowsocks/simple-obfs-android/tree/e610947d8ee71d682229e06b9aaf2aa86901f3bc)

## 测试

使用没有安装原版的 ARM64 测试手机。保留原版包名，签名与官方版不同，每次临时构建的签名也可能不同。卸载前请备份配置。调试包仅用于测试。

先测试普通 SS，然后选择 simple-obfs (built-in)，按实际配置填写 obfs=http;obfs-host=example.com。验证导入、连接、切换网络和熄屏重连。请勿将真实订阅或密码提交到公开仓库。

源代码许可见 LICENSE 和各上游项目。分发时请保留相应源码与授权声明。

## Build 7 统一代理模式

手机端从首页顶部或侧边栏打开“代理模式”。模式保存在本机公共设置中，服务启动时将其应用到当前配置的运行副本，主连接和 UDP 回退共用同一模式。切换节点、订阅刷新和导入文件不影响选择。连接期间更改模式将重新连接。旧的自定义规则文件不再参与这三个模式。

- GFWList（默认）按打包的域名和 IP 规则分流，未命中默认直连。generate.py 转换 [GFWList](https://github.com/gfwlist/gfwlist)（LGPL-2.1），跳过不能精确表达的路径和特殊正则。
- 绕过局域网和中国大陆使用上游 LAN 规则、[china-operator-ip](https://github.com/gaoyifan/china-operator-ip) 的 IPv4 和 IPv6 网段及 .cn 域名规则，并包含代理列表。IP 归属及 CDN 节点会影响识别效果。
- 全局模式不加载分流 ACL，适用于 VPN 接管的流量。

build.sh 依次应用 embedded.patch、route.patch、modes.patch。构建时下载规则，手机端离线读取。仅改动辅助脚本或补丁时可手动触发 Actions。保留空列表和首个节点自动选中行为。

安装测试请检查两个入口的选择同步、连接时切换、重启、更新订阅和导入带 route 字段的节点，并使用实际出口日志确认流量路径。调试签名可能变化，卸载前请备份。
