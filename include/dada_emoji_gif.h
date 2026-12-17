/**
 * @file dada_emoji_gif.h
 * @brief DaDa 机器人 GIF 表情组件 —— 21 个小智标准命名的动态表情
 *
 * 本组件提供 21 个动态 GIF（240x240，程序化生成，无外部素材），
 * 全部按小智 AI（xiaozhi-esp32）EmojiCollection 的标准文件名命名。
 * GIF 文件位于组件的 gifs/ 目录，可用 LVGL 从文件系统加载，
 * 或直接在小智 AI 网页控制台上传 gifs/ 内的文件使用。
 */

#ifndef DADA_EMOJI_GIF_H
#define DADA_EMOJI_GIF_H

#ifdef __cplusplus
extern "C" {
#endif

/** 组件版本字符串，例如 "1.0.0" */
const char *dada_emoji_gif_get_version(void);

/** 表情数量（21） */
int dada_emoji_gif_get_count(void);

/**
 * 按序号取小智标准表情名（不含 .gif 后缀），序号 0..20。
 * 越界返回 NULL。
 */
const char *dada_emoji_gif_get_name(int index);

#ifdef __cplusplus
}
#endif

#endif /* DADA_EMOJI_GIF_H */
