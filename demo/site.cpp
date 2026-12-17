// 教学调用点。编译时引入当前阶段的原始 log.h。
#ifndef OMIT_MODULE
#define LOG_MODULE_ID "demo"
#endif
#include <tbox/log.h>

void relay() {
    LogInfo("value=%d", 7);
}

void origin() {
    LogInfo("value=%d", 7);
    relay();
}

int main() {
    origin();
    return 0;
}
