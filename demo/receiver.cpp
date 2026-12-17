// 教学用接收器。仅填补 LogPrintfFunc 的定义，字段由当年的原版头文件传来。
// 保持 C 语法兼容，下一课也可以把它作为 C 编译单元单独链接。
#include <stdarg.h>
#include <stdio.h>
#define LOG_MODULE_ID "receiver"
#include <tbox/log.h>

void LogPrintfFunc(const char *module, const char *function, const char *file,
                   int line, int level, const char *format, ...) {
    printf("%s|%s|%s|%d|%d|", module ? module : "<none>", function, file, line, level);
    va_list args;
    va_start(args, format);
    vprintf(format, args);
    va_end(args);
    putchar('\n');
}
