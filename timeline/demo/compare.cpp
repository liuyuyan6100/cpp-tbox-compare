// 对照示例。两个条件编译块仅供完整框架使用，时间线走轻量接收器。
#define LOG_MODULE_ID "demo"
#include <cstdio>
#include <cstring>
#ifdef DEVELOP
#include <tbox/base/log.h>
#include <tbox/base/log_impl.h>
#include <tbox/base/log_output.h>
static void brief(const LogContent* m, void*) {
    std::printf("%s|%s|%s|%d|%d|%.*s\n", m->module_id, m->func_name, m->file_name,
                m->line, m->level, int(m->text_len), m->text_ptr);
}
#else
#include <tbox/log.h>
#endif

static void relay() {
    LogInfo("value=%d", 7);
}

static void origin() {
    LogInfo("value=%d", 7);
    relay();
}

int main(int argc, char** argv) {
    const char *mode = argc == 2 ? argv[1] : "site";
#ifdef DEVELOP
    if (!std::strcmp(mode, "custom")) {
        auto id = LogAddPrintfFunc(brief, nullptr);
        origin();
        return LogRemovePrintfFunc(id) ? 0 : 1;
    }
    if (std::strcmp(mode, "off")) LogOutput_Enable();
#endif
    if (!std::strcmp(mode, "levels")) {
        LogInfo("info");
        LogDbg("debug");
        LogTrace("trace");
    } else {
        origin();
    }
    return 0;
}
