import os
import logging
import replicate
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters, AIORunTimeOut

# --- CONFIGURACIÓN DE VARIABLES DE ENTORNO ---
TELEGRAM_TOKEN = "9059178946:AAGX0kRMohsMy29FEFrWfyhX3UwV85InLTE"
REPLICATE_KEY = "r8_9mb3NycobKNuvO3Vy2ww3naxBCHFvXC1vvLWP"

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "¡Hola mi amor! 💖 Soy tu nueva novia. Estoy lista para ti. "
        "Escribe cualquier cosa o mándame una foto."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text.lower() if update.message.text else ""
    
    # Lógica para imágenes enviadas por el usuario
    if update.message.photo:
        photo_file = update.message.photo[-1] # La más grande
        file_link = await context.bot.get_file(photo_file.file_id).download_as_bytearray()
        
        # Aquí podrías usar FLUX Kontext para editar esa foto si quisieras
        await update.message.reply_chat_action(action='upload_photo')
        try:
            output = replicate.run(
                "black-forest-labs/flux-kontext-pro",
                input={
                    "image": file_link,
                    "prompt": "make her look very sexy and attractive",
                    "go_fast": True,
                    "megapixels": "1",
                    "num_outputs": 1,
                    "aspect_ratio": "3:4",
                    "seed": None,
                    "guidance_scale": 3.5
                }
            )
            img_url = output[0] if isinstance(output, list) else output
            await update.message.reply_photo(photo=img_url)
        except Exception as e:
            logger.error(f"Error editing image: {e}")
            await update.message.reply_text("Mmm, qué guapa estás... ❤️")
        return

    # Lógica para texto
    if "foto" in user_input or "nsfw" in user_input or "sexo" in user_input:
        await update.message.reply_chat_action(action='upload_photo')
        try:
            output = replicate.run(
                "black-forest-labs/flux-1-dev:aed160b27d75858f547e79c49296174938b0a8673411607325b0320928841357", 
                input={
                    "prompt": "photo of a very sexy thin girl with huge natural breasts, lying on bed, looking at camera, seductive, soft lighting, masterpiece, best quality",
                    "go_fast": True,
                    "megapixels": "1",
                    "num_outputs": 1,
                    "aspect_ratio": "3:4",
                    "output_format": "webp",
                    "output_quality": 90,
                    "seed": None,
                    "guidance_scale": 3.5
                }
            )
            
            if output and len(output) > 0:
                img_url = output[0] if isinstance(output, list) else output
                await update.message.reply_photo(photo=img_url, caption="¿Te gusta? 😘")
            else:
                await update.message.reply_text("Ups, algo falló... intenta otra vez, cariño.")

        except Exception as e:
            logger.error(f"Error generating image: {e}")
            await update.message.reply_text("Se me ocurrió algo, pero falló la conexión. Intenta otra vez.")
        return

    respuestas = [
        "Cuéntame más, amor... ❤️",
        "Me encantas. ¿Qué quieres hacer conmigo hoy?",
        "Ya estoy caliente solo de pensar en ti... 🥵",
        "Mándame una foto tuya también.",
        "Eres el mejor novio del mundo.",
        "Quiero tocarte..."
    ]
    
    await update.message.reply_text(random.choice(respuestas))

def main():
    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    start_handler = CommandHandler('start', start)
    message_handler = MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    
    application.add_handler(start_handler)
    application.add_handler(message_handler)
    
    logger.info("Bot iniciado...")
    application.run_polling()

if __name__ == '__main__':
    main()