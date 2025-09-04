import os
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Set your API keys here
TELEGRAM_BOT_API = '8143501917:AAHdHVmf4t07B434Y632nRhdJvO0HKXY7Z4'
REMOVE_BG_API_KEY = 'SRXPMkajxQNX9My31v4aqFBh'  # Replace this with your Remove.bg API key

# Function to remove background from image
def remove_background(image_path):
    url = 'https://api.remove.bg/v1.0/removebg'
    with open(image_path, 'rb') as file:
        response = requests.post(
            url,
            files={'image_file': file},
            data={'size': 'auto'},
            headers={'X-Api-Key': REMOVE_BG_API_KEY}
        )
        
    if response.status_code == 200:
        output_file = "no_bg.png"
        with open(output_file, 'wb') as out_file:
            out_file.write(response.content)
        return output_file
    else:
        print("Error:", response.status_code, response.text)
        return None

# Command handler to start the bot
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Send me an image, and I’ll remove the background for you!")

# Handler for processing images
async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message.photo:
        # Get the highest resolution photo
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        image_path = 'user_image.png'
        await file.download_to_drive(image_path)
        
        # Remove background
        output_path = remove_background(image_path)
        if output_path:
            # Send the processed image back to the user
            with open(output_path, 'rb') as photo_file:
                await update.message.reply_photo(photo=photo_file)
            os.remove(output_path)  # Clean up the output image
        else:
            await update.message.reply_text("Failed to remove the background. Try again later.")
        
        # Clean up the original image
        os.remove(image_path)
    else:
        await update.message.reply_text("Please send a photo.")

# Main function to set up and run the bot
def main():
    app = ApplicationBuilder().token(TELEGRAM_BOT_API).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO, handle_image))

    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
