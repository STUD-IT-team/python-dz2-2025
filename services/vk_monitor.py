import time
import os
import tempfile
import asyncio
import vk_api
import requests
from io import BytesIO
from core.bot import bot
from core.resources import TG_CHAT_ID, TG_FROM_VK_RESEND_TOPIC_ID, VK_GROUP_ID, VK_TOKEN, VK_CHECK_INTERVAL, LAST_POST_FILE, VK_MONITOR_ENABLED
from aiogram.types import InputMediaPhoto, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.exceptions import TelegramBadRequest


vk_session = vk_api.VkApi(token=VK_TOKEN)
vk = vk_session.get_api()

async def start():
    if not VK_MONITOR_ENABLED:
        print("VK monitor disabled")
        return
    print("Starting VK monitor...")
    while True:
        await check_vk()
        await asyncio.sleep(VK_CHECK_INTERVAL)

def get_last_post_id():
    try:
        with open(LAST_POST_FILE, "r") as f:
            return int(f.read().strip())
    except:
        return 0

def save_last_post_id(post_id):
    with open(LAST_POST_FILE, "w") as f:
        f.write(str(post_id))

def download_file_to_temp(url, suffix=".tmp"):
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(response.content)
            return tmp.name
    except Exception as e:
        print(f"Downloading error {url}: {e}")
        return None

async def send_post(post):
    text = post.get('text', '').strip()
    attachments = post.get('attachments', [])
    post_id = post['id']
    owner_id = post['owner_id']
    post_url = f"https://vk.com/wall{owner_id}_{post_id}"

    # Cheking is video or poll attached to the post
    has_video = any(att['type'] == 'video' for att in attachments)
    has_poll = any(att['type'] == 'poll' for att in attachments)
    sent_anything = False

    try:
        # Photo album + text as desc to first
        photo_attachments = [att for att in attachments if att['type'] == 'photo']
        if photo_attachments:
            media_group = []
            temp_files = []
            for i, att in enumerate(photo_attachments):
                sizes = att['photo']['sizes']
                photo_url = max(sizes, key=lambda s: s.get('height',0)*s.get('width',0))['url']
                photo_path = download_file_to_temp(photo_url, ".jpg")
                if photo_path:
                    temp_files.append(photo_path)
                    if i == 0 and text:
                        media_group.append(InputMediaPhoto(
                            media=FSInputFile(photo_path),
                            caption=text[:1024]
                        ))
                    else:
                        media_group.append(InputMediaPhoto(media=FSInputFile(photo_path)))
            if media_group:
                try:
                    await bot.send_media_group(
                        chat_id=TG_CHAT_ID,
                        media=media_group,
                        message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
                    )
                    if text and len(text) > 1024:
                        await bot.send_message(
                            chat_id=TG_CHAT_ID,
                            text=text[1024:],
                            message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
                        )
                    sent_anything = True
                finally:
                    for path in temp_files:
                        os.unlink(path)

        # If there's no photo, but text is there, sending text
        if text and not sent_anything:
            await bot.send_message(
                chat_id=TG_CHAT_ID,
                text=text[:4096],
                disable_web_page_preview=False,
                message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
            )
            if len(text) > 4096:
                await bot.send_message(
                    chat_id=TG_CHAT_ID,
                    text=text[4096:],
                    message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
                )
            sent_anything = True

        # Docs
        for att in attachments:
            if att['type'] == 'doc':
                doc = att['doc']
                doc_url = doc['url']
                doc_path = download_file_to_temp(doc_url, f".{doc.get('ext', 'bin')}")
                if doc_path:
                    filename = f"{doc.get('title', 'document')}.{doc.get('ext', 'bin')}"
                    try:
                        await bot.send_document(
                            chat_id=TG_CHAT_ID,
                            document=FSInputFile(doc_path, filename=filename),
                            message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
                        )
                        sent_anything = True
                    finally:
                        os.unlink(doc_path)

        # Video
        if has_video:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📹 К посту прикреплено видео", url=post_url)]
            ])
            if sent_anything:
                await bot.send_message(
                    chat_id=TG_CHAT_ID,
                    text="📹 К посту прикреплено видео",
                    reply_markup=keyboard,
                    message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
                )
            else:
                await bot.send_message(
                    chat_id=TG_CHAT_ID,
                    text="📹 Видео в оригинальном посте",
                    reply_markup=keyboard,
                    message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
                )
            sent_anything = True

        # Poll
        if has_poll:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📊 К посту прикреплён опрос", url=post_url)]
            ])
            if sent_anything:
                await bot.send_message(
                    chat_id=TG_CHAT_ID,
                    text="📊 К посту прикреплён опрос",
                    reply_markup=keyboard,
                    message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
                )
            else:
                await bot.send_message(
                    chat_id=TG_CHAT_ID,
                    text="📊 В посте есть опрос",
                    reply_markup=keyboard,
                    message_thread_id=TG_FROM_VK_RESEND_TOPIC_ID
                )
            sent_anything = True

        if not sent_anything:
            print(f"Empty post ID {post_id} — ignoring")
            return

    except TelegramBadRequest as e:
        print(f"Telegram error: {e}")
    except Exception as e:
        print(f"General error while sending post ID {post_id}: {e}")

async def check_vk():
    #Checking new posts in VK group
    last_id = get_last_post_id()
    try:
        response = vk.wall.get(owner_id=VK_GROUP_ID, count=5, filter="owner", extended=1)
        posts = response['items']

        # If there is no file, init it, but send nothing
        if last_id == 0 and not os.path.exists(LAST_POST_FILE):
            if posts:
                save_last_post_id(posts[0]['id'])
                print(f"First launch: skipping all old posts. Next post should have ID > {posts[0]['id']}")
            return

        # Filtering new posts
        new_posts = [p for p in posts if p['id'] > last_id]
        new_posts.sort(key=lambda x: x['id'])

        for post in new_posts:
            print(f"Sending post ID: {post['id']}")
            await send_post(post)
            save_last_post_id(post['id'])
            await asyncio.sleep(1)

    except Exception as e:
        print(f"Error getting posts from VK: {e}")
