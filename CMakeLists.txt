# DaDa 机器人 GIF 表情组件
#
# 内容本体是 gifs/ 目录下的 21 个动态 GIF（240x240，程序化生成）。
# 本组件只提供极简 C API 用于查询版本/数量/文件名；
# 用 LVGL 从文件系统加载，或直接在小智 AI 网页控制台上传 gifs/ 内的文件。

set(COMPONENT_SRCS "src/dada_emoji_gif.c")

idf_component_register(
    SRCS ${COMPONENT_SRCS}
    INCLUDE_DIRS "include"
    REQUIRES "lvgl"
)

target_compile_definitions(${COMPONENT_LIB} PRIVATE
    DADA_EMOJI_GIF_VERSION="1.0.0"
)

message(STATUS "DaDa Emoji GIF Component: 21 GIFs at ${CMAKE_CURRENT_SOURCE_DIR}/gifs")
