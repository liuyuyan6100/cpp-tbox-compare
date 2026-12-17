use std::fmt;

/// 这六个值与本阶段 C++ 的日志等级一一对应。
#[derive(Debug, Copy, Clone, Eq, PartialEq)]
#[repr(u8)]
pub enum Level {
    Fatal = 0,
    Error = 1,
    Warn = 2,
    Info = 3,
    Debug = 4,
    Trace = 5,
}

/// 一次调用的上下文。正文仅在本次同步调用期间借用。
pub struct Record<'a> {
    pub module: Option<&'a str>,
    pub function: &'static str,
    pub file: &'static str,
    pub line: u32,
    pub level: Level,
    pub message: fmt::Arguments<'a>,
}

/// 应用提供接收器。核心库不选择控制台、文件或其他输出位置。
pub trait Sink {
    fn write(&mut self, record: Record<'_>);
}

/// 文件和行号取自调用处。函数标识由调用者提供，编译器只检查它是否存在。
#[macro_export]
macro_rules! record {
    ($sink:expr, $module:expr, $site:ident, Debug, $($arg:tt)+) => {
        $crate::__debug_record!($sink, $module, $site, $($arg)+)
    };
    ($sink:expr, $module:expr, $site:ident, Trace, $($arg:tt)+) => {
        $crate::__trace_record!($sink, $module, $site, $($arg)+)
    };
    ($sink:expr, $module:expr, $site:ident, $level:ident, $($arg:tt)+) => {
        $crate::record!(@emit $sink, $module, $site, $level, $($arg)+)
    };
    (@emit $sink:expr, $module:expr, $site:ident, $level:ident, $($arg:tt)+) => {{
        let _ = $site;
        $crate::log::Sink::write(&mut $sink, $crate::log::Record {
            module: ($module).into(),
            function: stringify!($site),
            file: file!(),
            line: line!(),
            level: $crate::log::Level::$level,
            message: format_args!($($arg)+),
        });
    }};
}

#[doc(hidden)]
#[cfg(feature = "debug-log")]
#[macro_export]
macro_rules! __debug_record {
    ($sink:expr, $module:expr, $site:ident, $($arg:tt)+) => {
        $crate::record!(@emit $sink, $module, $site, Debug, $($arg)+)
    };
}

#[doc(hidden)]
#[cfg(not(feature = "debug-log"))]
#[macro_export]
macro_rules! __debug_record {
    ($($unused:tt)*) => {{}};
}

#[doc(hidden)]
#[cfg(feature = "trace-log")]
#[macro_export]
macro_rules! __trace_record {
    ($sink:expr, $module:expr, $site:ident, $($arg:tt)+) => {
        $crate::record!(@emit $sink, $module, $site, Trace, $($arg)+)
    };
}

#[doc(hidden)]
#[cfg(not(feature = "trace-log"))]
#[macro_export]
macro_rules! __trace_record {
    ($($unused:tt)*) => {{}};
}

#[macro_export]
macro_rules! tag {
    ($sink:expr, $module:expr, $site:ident) => {
        $crate::record!($sink, $module, $site, Trace, "==> Run Here <==")
    };
}

#[macro_export]
macro_rules! undo {
    ($sink:expr, $module:expr, $site:ident) => {
        $crate::record!($sink, $module, $site, Warn, "!!! Undo !!!")
    };
}
