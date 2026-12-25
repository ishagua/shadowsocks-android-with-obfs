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

## 默认分流与节点列表

从第 6 次构建起，build.sh 另行应用 route.patch，并使用 generate.py 将 [GFWList](https://github.com/gfwlist/gfwlist)（LGPL-2.1）转换为 ACL。每次构建获取当时的列表，日志记录上游时间、原文 SHA-256 和转换数。手机端离线加载打包规则。已有自定义规则文件优先，不会被自动覆盖。默认直连，按域名和 IP 配置代理，保留可转换的直连例外。路径、特殊正则等无法精确转换的规则跳过。

首次导入默认使用自定义规则。已有配置、当前节点继承的路由和 JSON 中显式指定的 route 保持原有优先级。首次启动不再自动生成示例节点，导入首个节点后自动选中。真实服务器可使用 8388 端口。

仅修改 route.patch 或 generate.py 后，需手动运行工作流。真机测试请核对列表初始为空、首次订阅自动选中、规则编辑后重启仍保留，并比对命中与未命中的实际流量。
