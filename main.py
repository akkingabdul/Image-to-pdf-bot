import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext, CallbackQueryHandler
from PIL import Image
import asyncio
from io import BytesIO
import random

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = "8280536411:AAG-9fv9Ti4TBYD1M_AwA2qqEkfWJ8exVlo"  # Replace with your bot token
CHANNEL_USERNAME = "@kbclooter"  # Replace with your channel username

# Store user data
user_data = {}

# Animation sequences
PROCESSING_ANIMATIONS = [
    "⏳ Processing your images...",
    "📸 Optimizing image quality...",
    "🔄 Converting to PDF...",
    "📄 Generating PDF document...",
    "✨ Finalizing your PDF..."
]

UPLOAD_ANIMATIONS = [
    "📤 Uploading your PDF...",
    "🚀 Almost done...",
    "📦 Preparing download..."
]

async def send_animated_message(update, context, text, animation_list, delay=1.5):
    """Send animated messages with sequential updates"""
    message = await update.message.reply_text(animation_list[0])
    for animation_text in animation_list[1:]:
        await asyncio.sleep(delay)
        await message.edit_text(animation_text)
    return message

async def edit_animated_message(query, animation_list, delay=1.5):
    """Edit message with animations for callback queries"""
    await query.edit_message_text(animation_list[0])
    for animation_text in animation_list[1:]:
        await asyncio.sleep(delay)
        await query.edit_message_text(animation_text)

async def start(update: Update, context: CallbackContext) -> None:
    user_id = update.effective_user.id
    
    # Send welcome animation
    welcome_animations = [
        "✨ Initializing Image to PDF Bot...",
        "🖼️ Loading converter engine...",
        "📄 Preparing your dashboard...",
        "🚀 Ready to convert!"
    ]
    
    welcome_msg = await update.message.reply_text(welcome_animations[0])
    for anim_text in welcome_animations[1:]:
        await asyncio.sleep(1)
        await welcome_msg.edit_text(anim_text)
    
    await asyncio.sleep(0.5)
    await welcome_msg.delete()
    
    # Check if user is in channel
    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ['member', 'administrator', 'creator']:
            await show_dashboard(update, context)
        else:
            await force_join_channel(update, context)
    except Exception as e:
        logger.error(f"Error checking channel membership: {e}")
        await force_join_channel(update, context)

async def force_join_channel(update: Update, context: CallbackContext) -> None:
    keyboard = [
        [InlineKeyboardButton("🎯 JOIN CHANNEL", url=f"https://t.me/{CHANNEL_USERNAME[1:]}")],
        [InlineKeyboardButton("✅ VERIFY JOIN", callback_data="check_join")],
        [InlineKeyboardButton("🔄 REFRESH", callback_data="check_join")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🛡️ *PREMIUM ACCESS REQUIRED* 🛡️\n\n"
        "📋 To unlock full features, join our official channel:\n"
        f"🔗 {CHANNEL_USERNAME}\n\n"
        "⭐ *Benefits:*\n"
        "• Unlimited conversions\n"
        "• High quality PDF output\n"
        "• Priority support\n"
        "• Latest updates\n\n"
        "👇 Click below to join & verify:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def check_join(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    user_id = query.from_user.id
    
    # Verification animation
    verify_animations = [
        "🔍 Checking membership...",
        "📡 Verifying credentials...",
        "✅ Almost there..."
    ]
    
    await query.answer()
    await edit_animated_message(query, verify_animations, 1)
    
    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ['member', 'administrator', 'creator']:
            success_animations = [
                "🎉 Verification Successful!",
                "✨ Welcome Premium User!",
                "🚀 Loading your dashboard..."
            ]
            await edit_animated_message(query, success_animations, 1)
            await asyncio.sleep(1)
            await show_dashboard_after_join(query, context)
        else:
            keyboard = [
                [InlineKeyboardButton("🎯 JOIN CHANNEL", url=f"https://t.me/{CHANNEL_USERNAME[1:]}")],
                [InlineKeyboardButton("✅ VERIFY JOIN", callback_data="check_join")],
                [InlineKeyboardButton("🔄 REFRESH", callback_data="check_join")]
            ]
            await query.edit_message_text(
                "❌ *ACCESS DENIED* ❌\n\n"
                "You haven't joined our channel yet.\n"
                "Please join to unlock all features! 🔓",
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="Markdown"
            )
    except Exception as e:
        logger.error(f"Error checking channel membership: {e}")
        await query.edit_message_text("❌ Verification failed. Please try again.")

async def show_dashboard_after_join(query, context: CallbackContext) -> None:
    keyboard = [
        [InlineKeyboardButton("🖼️ IMAGE TO PDF", callback_data="image_to_pdf")],
        [InlineKeyboardButton("📊 MY STATISTICS", callback_data="stats")],
        [InlineKeyboardButton("ℹ️ HELP & GUIDE", callback_data="help")],
        [InlineKeyboardButton("⭐ RATE BOT", callback_data="rate")],
        [InlineKeyboardButton("🔄 REFRESH", callback_data="back_to_dashboard")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.message.reply_text(
        "🎊 *PREMIUM DASHBOARD* 🎊\n\n"
        "✨ *Available Features:*\n"
        "• 🖼️ Convert multiple images to PDF\n"
        "• 📊 Track your conversion history\n"
        "• 🚀 Fast and high-quality processing\n"
        "• 💫 Unlimited conversions\n\n"
        "👇 Select an option to begin:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def show_dashboard(update: Update, context: CallbackContext) -> None:
    keyboard = [
        [InlineKeyboardButton("🖼️ IMAGE TO PDF", callback_data="image_to_pdf")],
        [InlineKeyboardButton("📊 MY STATISTICS", callback_data="stats")],
        [InlineKeyboardButton("ℹ️ HELP & GUIDE", callback_data="help")],
        [InlineKeyboardButton("⭐ RATE BOT", callback_data="rate")],
        [InlineKeyboardButton("🔄 REFRESH", callback_data="back_to_dashboard")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🏠 *MAIN DASHBOARD* 🏠\n\n"
        "🚀 *Premium Features Available:*\n"
        "• 🖼️ Multi-image PDF conversion\n"
        "• 📊 Real-time statistics\n"
        "• ⚡ Lightning fast processing\n"
        "• 🎨 High-quality output\n\n"
        "🎯 Choose your action:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def button_handler(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    await query.answer()
    
    if query.data == "image_to_pdf":
        await start_image_to_pdf(query, context)
    elif query.data == "stats":
        await show_stats(query, context)
    elif query.data == "help":
        await show_help(query, context)
    elif query.data == "back_to_dashboard":
        await show_dashboard_callback(query, context)
    elif query.data == "rate":
        await show_rate(query, context)
    elif query.data == "convert_now":
        await convert_from_button(query, context)
    elif query.data == "cancel_process":
        await cancel_from_button(query, context)
    elif query.data == "refresh_stats":
        await show_stats(query, context)

async def start_image_to_pdf(query, context: CallbackContext) -> None:
    user_id = query.from_user.id
    user_data[user_id] = {"images": [], "converting": True}
    
    loading_animations = [
        "🎬 Starting PDF Converter...",
        "🖼️ Initializing image processor...",
        "📄 Ready to receive images!"
    ]
    
    await edit_animated_message(query, loading_animations, 1)
    
    keyboard = [
        [InlineKeyboardButton("🔄 CONVERT NOW", callback_data="convert_now")],
        [InlineKeyboardButton("❌ CANCEL", callback_data="cancel_process")],
        [InlineKeyboardButton("🔙 BACK TO DASHBOARD", callback_data="back_to_dashboard")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "🖼️ *IMAGE TO PDF CONVERTER* 🖼️\n\n"
        "📤 *How to use:*\n"
        "1. Send images one by one\n"
        "2. Maximum 10 images per PDF\n"
        "3. Click 'CONVERT NOW' when done\n"
        "4. Download your PDF instantly!\n\n"
        "💡 *Pro Tips:*\n"
        "• Send images in desired order\n"
        "• Supported: JPG, PNG, JPEG\n"
        "• Auto-optimized quality\n"
        "• Fast processing guaranteed\n\n"
        "🎯 *Ready when you are!* Send your first image:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def handle_image(update: Update, context: CallbackContext) -> None:
    user_id = update.effective_user.id
    
    if user_id not in user_data or not user_data[user_id].get("converting", False):
        keyboard = [
            [InlineKeyboardButton("🖼️ START CONVERTER", callback_data="image_to_pdf")],
            [InlineKeyboardButton("🔙 DASHBOARD", callback_data="back_to_dashboard")]
        ]
        await update.message.reply_text(
            "❌ *Action Required*\n\n"
            "Please start the Image to PDF converter first!",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
        return
    
    if len(user_data[user_id]["images"]) >= 10:
        keyboard = [
            [InlineKeyboardButton("🔄 CONVERT NOW", callback_data="convert_now")],
            [InlineKeyboardButton("❌ CANCEL", callback_data="cancel_process")]
        ]
        await update.message.reply_text(
            "📊 *Maximum Limit Reached*\n\n"
            "You've reached the maximum of 10 images.\n"
            "Click 'CONVERT NOW' to generate your PDF!",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
        return
    
    # Download animation
    download_animations = [
        "📥 Downloading image...",
        "🖼️ Processing image data...",
        "✅ Image received successfully!"
    ]
    
    download_msg = await update.message.reply_text(download_animations[0])
    for anim_text in download_animations[1:]:
        await asyncio.sleep(1)
        await download_msg.edit_text(anim_text)
    
    # Download the image
    photo_file = await update.message.photo[-1].get_file()
    image_data = await photo_file.download_as_bytearray()
    
    user_data[user_id]["images"].append(image_data)
    
    count = len(user_data[user_id]["images"])
    await download_msg.delete()
    
    # Send success message with progress and buttons
    progress_bar = "🟩" * count + "⬜" * (10 - count)
    
    keyboard = [
        [InlineKeyboardButton("🔄 CONVERT NOW", callback_data="convert_now")],
        [InlineKeyboardButton("📤 SEND MORE IMAGES", callback_data="continue_sending")],
        [InlineKeyboardButton("❌ CANCEL", callback_data="cancel_process")]
    ]
    
    await update.message.reply_text(
        f"✅ *IMAGE {count} ADDED SUCCESSFULLY!*\n\n"
        f"📊 Progress: {count}/10 images\n"
        f"{progress_bar}\n\n"
        "💫 *Next Steps:*\n"
        "• Send more images (up to 10)\n"
        "• Or click 'CONVERT NOW' to generate PDF\n"
        "• Use 'CANCEL' to start over",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def convert_from_button(query, context: CallbackContext) -> None:
    """Handle convert button click"""
    user_id = query.from_user.id
    
    if user_id not in user_data or not user_data[user_id].get("images"):
        keyboard = [
            [InlineKeyboardButton("🖼️ SEND IMAGES", callback_data="image_to_pdf")],
            [InlineKeyboardButton("🔙 DASHBOARD", callback_data="back_to_dashboard")]
        ]
        await query.edit_message_text(
            "❌ *No Images Found*\n\n"
            "Please send some images first before converting!",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
        return
    
    # Create a mock update object to use the convert function
    class MockUpdate:
        def __init__(self, query):
            self.effective_user = query.from_user
            self.message = query.message
    
    mock_update = MockUpdate(query)
    await convert_to_pdf(mock_update, context)

async def cancel_from_button(query, context: CallbackContext) -> None:
    """Handle cancel button click"""
    user_id = query.from_user.id
    if user_id in user_data:
        user_data[user_id]["images"] = []
        user_data[user_id]["converting"] = False
    
    cancel_animations = [
        "🔄 Cancelling operation...",
        "🧹 Cleaning up...",
        "✅ Operation cancelled!"
    ]
    
    await edit_animated_message(query, cancel_animations, 1)
    
    keyboard = [
        [InlineKeyboardButton("🖼️ START NEW", callback_data="image_to_pdf")],
        [InlineKeyboardButton("🔙 DASHBOARD", callback_data="back_to_dashboard")]
    ]
    
    await query.edit_message_text(
        "🎯 *Operation Cancelled*\n\n"
        "Your current conversion has been cancelled.\n"
        "You can start a new conversion anytime!",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def convert_to_pdf(update: Update, context: CallbackContext) -> None:
    user_id = update.effective_user.id
    
    if user_id not in user_data or not user_data[user_id].get("images"):
        keyboard = [
            [InlineKeyboardButton("🖼️ SEND IMAGES", callback_data="image_to_pdf")],
            [InlineKeyboardButton("🔙 DASHBOARD", callback_data="back_to_dashboard")]
        ]
        await update.message.reply_text(
            "❌ *No Images Found*\n\n"
            "Please send some images first before converting!",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
        return
    
    images = user_data[user_id]["images"]
    
    if not images:
        keyboard = [
            [InlineKeyboardButton("🖼️ SEND IMAGES", callback_data="image_to_pdf")],
            [InlineKeyboardButton("🔙 DASHBOARD", callback_data="back_to_dashboard")]
        ]
        await update.message.reply_text(
            "❌ *Conversion Failed*\n\n"
            "No images to convert. Please send images first!",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
        return
    
    try:
        # Show processing message with buttons
        keyboard = [
            [InlineKeyboardButton("⏳ PROCESSING...", callback_data="processing")],
            [InlineKeyboardButton("❌ CANCEL", callback_data="cancel_process")]
        ]
        processing_msg = await update.message.reply_text(
            "⏳ *Starting Conversion Process...*",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        
        # Processing animation
        for anim_text in PROCESSING_ANIMATIONS:
            await asyncio.sleep(2)
            keyboard = [
                [InlineKeyboardButton(f"⏳ {anim_text}", callback_data="processing")],
                [InlineKeyboardButton("❌ CANCEL", callback_data="cancel_process")]
            ]
            await processing_msg.edit_text(
                f"*{anim_text}*",
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="Markdown"
            )
        
        # Convert images to PDF
        pdf_bytes = await convert_images_to_pdf(images)
        
        # Upload animation
        for anim_text in UPLOAD_ANIMATIONS:
            await asyncio.sleep(1.5)
            keyboard = [
                [InlineKeyboardButton(f"📤 {anim_text}", callback_data="uploading")],
                [InlineKeyboardButton("❌ CANCEL", callback_data="cancel_process")]
            ]
            await processing_msg.edit_text(
                f"*{anim_text}*",
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode="Markdown"
            )
        
        # Send the PDF
        await update.message.reply_document(
            document=BytesIO(pdf_bytes),
            filename="converted_images.pdf",
            caption="🎉 *YOUR PDF IS READY!* 🎉\n\n"
                   "✅ Conversion Successful!\n"
                   f"📄 Pages: {len(images)}\n"
                   "⚡ High Quality PDF\n\n"
                   "Thank you for using our service! 🌟"
        )
        
        # Update user stats
        if "stats" not in user_data[user_id]:
            user_data[user_id]["stats"] = {"conversions": 0, "images_converted": 0}
        
        user_data[user_id]["stats"]["conversions"] += 1
        user_data[user_id]["stats"]["images_converted"] += len(images)
        
        # Clear user data
        user_data[user_id]["images"] = []
        user_data[user_id]["converting"] = False
        
        await processing_msg.delete()
        
        # Show success dashboard with buttons
        keyboard = [
            [InlineKeyboardButton("🖼️ CONVERT MORE", callback_data="image_to_pdf")],
            [InlineKeyboardButton("📊 VIEW STATS", callback_data="stats")],
            [InlineKeyboardButton("🏠 MAIN MENU", callback_data="back_to_dashboard")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "✨ *CONVERSION COMPLETE!* ✨\n\n"
            "🎯 What would you like to do next?\n\n"
            "• Convert more images\n"
            "• Check your statistics\n"
            "• Return to main menu",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
        
    except Exception as e:
        logger.error(f"Error converting to PDF: {e}")
        keyboard = [
            [InlineKeyboardButton("🔄 TRY AGAIN", callback_data="image_to_pdf")],
            [InlineKeyboardButton("🔙 DASHBOARD", callback_data="back_to_dashboard")]
        ]
        await update.message.reply_text(
            "❌ *Conversion Failed*\n\n"
            "An error occurred while processing your images.\n"
            "Please try again with different images.",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )

async def convert_images_to_pdf(images):
    """Convert list of image bytes to PDF bytes"""
    pdf_bytes = BytesIO()
    
    # Convert images to RGB and create PDF
    converted_images = []
    for img_data in images:
        img = Image.open(BytesIO(img_data))
        if img.mode != 'RGB':
            img = img.convert('RGB')
        converted_images.append(img)
    
    # Save as PDF
    if converted_images:
        converted_images[0].save(
            pdf_bytes,
            format='PDF',
            save_all=True,
            append_images=converted_images[1:] if len(converted_images) > 1 else [],
            quality=95,
            optimize=True
        )
    
    pdf_bytes.seek(0)
    return pdf_bytes.getvalue()

async def show_stats(query, context: CallbackContext) -> None:
    user_id = query.from_user.id
    
    stats_animations = [
        "📊 Loading statistics...",
        "📈 Analyzing your data...",
        "✅ Ready to display!"
    ]
    
    await edit_animated_message(query, stats_animations, 1)
    
    if user_id not in user_data or "stats" not in user_data[user_id]:
        stats_text = (
            "📊 *YOUR STATISTICS*\n\n"
            "📝 No conversions yet!\n"
            "Start converting images to see your amazing stats here! 🚀\n\n"
            "💫 Your journey begins now!"
        )
    else:
        stats = user_data[user_id]["stats"]
        avg_images = stats['images_converted'] / stats['conversions'] if stats['conversions'] > 0 else 0
        
        # Create achievement badges
        badges = []
        if stats['conversions'] >= 10:
            badges.append("🏆 PDF Master")
        if stats['images_converted'] >= 50:
            badges.append("⭐ Image Pro")
        if avg_images >= 5:
            badges.append("🚀 Bulk Converter")
        
        badges_text = " | ".join(badges) if badges else "🎯 New User"
        
        stats_text = (
            f"📊 *YOUR STATISTICS*\n\n"
            f"🎯 {badges_text}\n\n"
            f"• 📄 PDFs Created: `{stats['conversions']}`\n"
            f"• 🖼️ Images Converted: `{stats['images_converted']}`\n"
            f"• 📈 Average per PDF: `{avg_images:.1f}` images\n\n"
            f"🌟 Keep up the great work! 💪"
        )
    
    keyboard = [
        [InlineKeyboardButton("🖼️ CONVERT IMAGES", callback_data="image_to_pdf")],
        [InlineKeyboardButton("🔄 REFRESH STATS", callback_data="refresh_stats")],
        [InlineKeyboardButton("🔙 BACK TO DASHBOARD", callback_data="back_to_dashboard")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(stats_text, reply_markup=reply_markup, parse_mode="Markdown")

async def show_help(query, context: CallbackContext) -> None:
    help_animations = [
        "📚 Loading guide...",
        "💡 Preparing tips...",
        "✅ Help center ready!"
    ]
    
    await edit_animated_message(query, help_animations, 1)
    
    help_text = (
        "💫 *IMAGE TO PDF HELP CENTER* 💫\n\n"
        
        "🎯 *QUICK START:*\n"
        "1. Click 'IMAGE TO PDF'\n"
        "2. Send images (max 10)\n"
        "3. Click 'CONVERT NOW'\n"
        "4. Download your PDF! 🎉\n\n"
        
        "📋 *SUPPORTED FORMATS:*\n"
        "• JPG, JPEG, PNG\n"
        "• High resolution images\n"
        "• Multiple images → Single PDF\n\n"
        
        "💡 *PRO TIPS:*\n"
        "• Send images in order for perfect PDF\n"
        "• Use 'CANCEL' to start over\n"
        "• Check stats to track progress\n"
        "• Join channel for premium features\n\n"
        
        "🛠️ *BUTTON GUIDE:*\n"
        "• 🖼️ IMAGE TO PDF - Start conversion\n"
        "• 🔄 CONVERT NOW - Generate PDF\n"
        "• ❌ CANCEL - Stop current operation\n"
        "• 🔙 BACK - Return to previous\n\n"
        
        "🚀 *NEED MORE HELP?*\n"
        "Contact support through our channel!"
    )
    
    keyboard = [
        [InlineKeyboardButton("🖼️ TRY CONVERSION", callback_data="image_to_pdf")],
        [InlineKeyboardButton("🔄 CONVERT NOW", callback_data="convert_now")],
        [InlineKeyboardButton("🎯 JOIN CHANNEL", url=f"https://t.me/{CHANNEL_USERNAME[1:]}")],
        [InlineKeyboardButton("🔙 BACK TO DASHBOARD", callback_data="back_to_dashboard")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(help_text, reply_markup=reply_markup, parse_mode="Markdown")

async def show_rate(query, context: CallbackContext) -> None:
    rate_text = (
        "⭐ *RATE OUR BOT* ⭐\n\n"
        "We hope you're enjoying our Image to PDF service!\n\n"
        "💫 *Features you loved:*\n"
        "• Fast and reliable conversion\n"
        "• High-quality PDF output\n"
        "• User-friendly interface\n"
        "• Premium customer support\n\n"
        "📝 Share your experience with others!\n\n"
        "Thank you for your support! 🙏"
    )
    
    keyboard = [
        [InlineKeyboardButton("👍 EXCELLENT", callback_data="rate_excellent")],
        [InlineKeyboardButton("😊 GOOD", callback_data="rate_good")],
        [InlineKeyboardButton("🔄 CONVERT MORE", callback_data="image_to_pdf")],
        [InlineKeyboardButton("🔙 BACK", callback_data="back_to_dashboard")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(rate_text, reply_markup=reply_markup, parse_mode="Markdown")

async def show_dashboard_callback(query, context: CallbackContext) -> None:
    dashboard_animations = [
        "🏠 Returning to dashboard...",
        "✨ Loading your menu...",
        "✅ Dashboard ready!"
    ]
    
    await edit_animated_message(query, dashboard_animations, 1)
    
    keyboard = [
        [InlineKeyboardButton("🖼️ IMAGE TO PDF", callback_data="image_to_pdf")],
        [InlineKeyboardButton("📊 MY STATISTICS", callback_data="stats")],
        [InlineKeyboardButton("ℹ️ HELP & GUIDE", callback_data="help")],
        [InlineKeyboardButton("⭐ RATE BOT", callback_data="rate")],
        [InlineKeyboardButton("🔄 REFRESH", callback_data="back_to_dashboard")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "🎊 *PREMIUM DASHBOARD* 🎊\n\n"
        "✨ *Your Conversion Hub:*\n"
        "• 🖼️ Instant PDF conversion\n"
        "• 📊 Real-time statistics\n"
        "• 🚀 Lightning fast processing\n"
        "• 💫 Premium features unlocked\n\n"
        "🎯 Choose your action:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def cancel(update: Update, context: CallbackContext) -> None:
    user_id = update.effective_user.id
    if user_id in user_data:
        user_data[user_id]["images"] = []
        user_data[user_id]["converting"] = False
    
    cancel_animations = [
        "🔄 Cancelling operation...",
        "🧹 Cleaning up...",
        "✅ Operation cancelled!"
    ]
    
    msg = await update.message.reply_text(cancel_animations[0])
    for anim_text in cancel_animations[1:]:
        await asyncio.sleep(1)
        await msg.edit_text(anim_text)
    
    await asyncio.sleep(0.5)
    await msg.delete()
    
    await show_dashboard(update, context)

async def handle_text(update: Update, context: CallbackContext) -> None:
    """Handle any text messages that are not commands"""
    user_id = update.effective_user.id
    
    if user_id in user_data and user_data[user_id].get("converting", False):
        keyboard = [
            [InlineKeyboardButton("🔄 CONVERT NOW", callback_data="convert_now")],
            [InlineKeyboardButton("❌ CANCEL", callback_data="cancel_process")],
            [InlineKeyboardButton("🔙 DASHBOARD", callback_data="back_to_dashboard")]
        ]
        await update.message.reply_text(
            "💡 *QUICK GUIDE* 💡\n\n"
            "📋 *Available Actions:*\n"
            "• Send more images (up to 10)\n"
            "• Click 'CONVERT NOW' to generate PDF\n"
            "• Use 'CANCEL' to stop operation\n\n"
            "🎯 You're in conversion mode!",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    else:
        keyboard = [
            [InlineKeyboardButton("🚀 START BOT", callback_data="back_to_dashboard")],
            [InlineKeyboardButton("🖼️ CONVERT NOW", callback_data="image_to_pdf")]
        ]
        await update.message.reply_text(
            "👋 *WELCOME TO IMAGE TO PDF BOT!* 👋\n\n"
            "Convert your images to beautiful PDFs instantly! 🌟\n\n"
            "Click below to begin:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )

def main() -> None:
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(BOT_TOKEN).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("convert", convert_to_pdf))
    application.add_handler(CommandHandler("cancel", cancel))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.PHOTO, handle_image))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Start the Bot
    print("🎉 ENHANCED IMAGE TO PDF BOT STARTED! 🎉")
    print("✨ Features: Convert/Cancel buttons everywhere, Full animations, Premium UI")
    print("🚀 Bot is running and ready to receive messages...")
    print("📢 Channel:", CHANNEL_USERNAME)
    application.run_polling()

if __name__ == '__main__':
    main()