/**
 * @file dada_emoji_gif.c
 * @brief DaDa 机器人 GIF 表情组件 —— 极简 API，内容本体是 gifs/ 目录
 *
 * 文件名顺序严格对齐小智 AI（xiaozhi-esp32）EmojiCollection 标准，
 * 与 otto-emoji-gif-component 同序，换设备零适配。
 */

#include "dada_emoji_gif.h"

#include <stddef.h>

#ifndef DADA_EMOJI_GIF_VERSION
#define DADA_EMOJI_GIF_VERSION "1.0.0"
#endif

/* 小智标准表情名（不含 .gif），顺序即 get_name() 的序号 0..20 */
static const char *const gif_names[] = {
    "neutral",     /* 中性   */
    "happy",       /* 开心   */
    "laughing",    /* 大笑   */
    "funny",       /* 俏皮   */
    "sad",         /* 难过   */
    "angry",       /* 生气   */
    "crying",      /* 哭泣   */
    "loving",      /* 喜爱   */
    "embarrassed", /* 害羞   */
    "surprised",   /* 惊讶   */
    "shocked",     /* 震惊   */
    "thinking",    /* 思考   */
    "winking",     /* 眨眼   */
    "cool",        /* 酷     */
    "relaxed",     /* 放松   */
    "delicious",   /* 美味   */
    "kissy",       /* 亲亲   */
    "confident",   /* 自信   */
    "sleepy",      /* 困倦   */
    "silly",       /* 搞怪   */
    "confused",    /* 困惑   */
};

#define GIF_COUNT ((int)(sizeof(gif_names) / sizeof(gif_names[0])))

const char *dada_emoji_gif_get_version(void)
{
    return DADA_EMOJI_GIF_VERSION;
}

int dada_emoji_gif_get_count(void)
{
    return GIF_COUNT;
}

const char *dada_emoji_gif_get_name(int index)
{
    if (index < 0 || index >= GIF_COUNT) {
        return NULL;
    }
    return gif_names[index];
}
