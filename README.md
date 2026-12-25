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
