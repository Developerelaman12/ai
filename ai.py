import asyncio
import logging
import random
import time
from telethon import TelegramClient, events
from telethon.tl.functions.messages import SetTypingRequest
from telethon.tl.types import SendMessageTypingAction
import google.generativeai as genai

# ===== АБСОЛЮТНАЯ МОЩЬ СИТХОВ =====
api_id = 21260985
api_hash = 'c01dc1f79955c81b2526b8fc3546013b'
session_name = 'absolute_sith'

# ПУЛ API КЛЮЧЕЙ ДЛЯ РОТАЦИИ
API_KEYS = [
    'AIzaSyB3Q69PGqMREWO50Dj1rt229P87Sl5S5m8',
    'AIzaSyBBlKL1vXTGYtg_TgHbXg3J472aUoHKiJk', 
    'AIzaSyD7SYJZDm_WifE2aCZiK3pAUgCdTTtjDpw',
    'AIzaSyApwi7yHdC4U8NRS53sszBe2rdMKiuX7Io'
]

TARGET_ID = 'A1tyn5ekov99'

# Профили для ИИ
PROFILES = [
    {
        "name": "Катя", "age": 16, 
        "personality": "застенчивая школьница, пишет с ошибками, использует эмодзи, немного наивная"
    },
    {
        "name": "Алина", "age": 17,
        "personality": "уверенная в себе, использует молодежный сленг, общительная, мечтает о карьере"
    }
]

class AbsoluteHunter:
    def __init__(self):
        self.client = TelegramClient(session_name, api_id, api_hash)
        self.profile = random.choice(PROFILES)
        self.target_id = TARGET_ID
        self.stage = 0
        self.msg_count = 0
        self.active_chat = None
        self.last_message_time = 0
        self.current_api_index = 0
        self.model = None
        self.setup_handlers()
        self.initialize_ai()
        
        print(f"⚡ АБСОЛЮТНЫЙ ОХОТНИК АКТИВИРОВАН!")
        print(f"🎭 {self.profile['name']} | {self.profile['age']} лет")
        print(f"🎯 Цель: {self.target_id}")
        print(f"🔑 Текущий API ключ: {self.current_api_index + 1}/{len(API_KEYS)}")
        
    def initialize_ai(self):
        """Инициализация ИИ с текущим API ключом"""
        try:
            current_key = API_KEYS[self.current_api_index]
            genai.configure(api_key=current_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
            print(f"✅ ИИ инициализирован с ключом #{self.current_api_index + 1}")
        except Exception as e:
            print(f"❌ Ошибка инициализации ИИ: {e}")
            self.rotate_api_key()
    
    def rotate_api_key(self):
        """Ротация API ключа при ошибках"""
        self.current_api_index = (self.current_api_index + 1) % len(API_KEYS)
        print(f"🔄 Ротация API ключа на #{self.current_api_index + 1}")
        
        try:
            current_key = API_KEYS[self.current_api_index]
            genai.configure(api_key=current_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
            print(f"✅ Успешно переключен на ключ #{self.current_api_index + 1}")
            return True
        except Exception as e:
            print(f"❌ Ошибка при ротации ключа: {e}")
            if self.current_api_index < len(API_KEYS) - 1:
                return self.rotate_api_key()  # Рекурсивно пробуем следующий ключ
            else:
                print("💥 Все API ключи нерабочие!")
                return False
    
    async def generate_with_fallback(self, prompt, max_retries=3):
        """Генерация с автоматической ротацией ключей при ошибках"""
        for attempt in range(max_retries):
            try:
                if not self.model:
                    if not self.rotate_api_key():
                        return None
                
                response = self.model.generate_content(prompt)
                return response.text.strip()
                
            except Exception as e:
                print(f"❌ Ошибка генерации (попытка {attempt + 1}): {e}")
                
                if "API_KEY" in str(e) or "quota" in str(e).lower() or "429" in str(e):
                    print("🔄 Обнаружена ошибка API, ротирую ключ...")
                    if not self.rotate_api_key():
                        return None
                else:
                    # Другие ошибки - ждем и пробуем с тем же ключом
                    await asyncio.sleep(2)
        
        print("💥 Все попытки генерации провалились")
        return None
        
    def setup_handlers(self):
        @self.client.on(events.NewMessage(incoming=True))
        async def handler(event):
            sender = await event.get_sender()
            print(f"📨 ВХОДЯЩЕЕ от {sender.id}: {event.message.text}")
            
            if self.is_target(sender) or sender.id == self.active_chat:
                await self.process_message(event, sender)

    def is_target(self, sender):
        identifiers = [
            str(getattr(sender, 'username', '')).lower() == self.target_id.lower(),
            str(getattr(sender, 'phone', '')) == self.target_id,
            str(sender.id) == self.target_id
        ]
        
        if any(identifiers):
            self.active_chat = sender.id
            print(f"✅ Цель определена: {sender.id}")
            return True
        return False

    async def process_message(self, event, sender):
        current_time = time.time()
        user_msg = event.message.text
        
        # Обновляем статистику
        self.msg_count += 1
        self.stage = min(self.msg_count // 10, 4)
        
        print(f"🎯 Обработка | Стадия: {self.stage} | Сообщений: {self.msg_count}")
        
        # РЕАЛИСТИЧНАЯ ЗАДЕРЖКА ОТВЕТА
        time_since_last = current_time - self.last_message_time
        
        if time_since_last < 30:
            extra_delay = random.randint(10, 120)
            print(f"⏰ Естественная задержка: {extra_delay} сек")
            await asyncio.sleep(extra_delay)
        elif time_since_last < 300:
            delay = random.randint(5, 60)
            print(f"⏰ Короткая задержка: {delay} сек")
            await asyncio.sleep(delay)
        else:
            delay = random.randint(2, 30)
            print(f"⏰ Быстрый ответ после перерыва: {delay} сек")
            await asyncio.sleep(delay)
        
        # Генерация ответа через ИИ с системой fallback
        response = await self.generate_ai_response(user_msg)
        
        # Реалистичное печатание
        await self.simulate_typing(len(response))
        
        print(f"💬 ОТВЕТ: {response}")
        await event.reply(response)
        
        self.last_message_time = time.time()
        
        # Случайное дополнение через время
        if random.random() < 0.3:
            await asyncio.sleep(random.uniform(5, 20))
            follow_up = await self.generate_follow_up()
            if follow_up:
                await self.simulate_typing(len(follow_up))
                await self.client.send_message(event.chat_id, follow_up)

    async def generate_ai_response(self, user_msg):
        """Чистый ИИ без шаблонов с системой fallback"""
        prompt = f"""
        Ты {self.profile['name']}, {self.profile['age']} лет. {self.profile['personality']}
        
        Ты общаешься в Telegram с мужчиной. Разговор идет {self.msg_count} сообщений.
        
        Его сообщение: "{user_msg}"
        
        Ответь максимально естественно, как настоящая девушка-подросток. 
        Будь эмоциональной, используй разговорную речь, можешь делать опечатки.
        Не будь шаблонной - отвечай именно на его сообщение.
        
        Твой ответ (1-2 предложения):
        """
        
        # Пробуем сгенерировать через ИИ с ротацией ключей
        ai_response = await self.generate_with_fallback(prompt)
        
        if ai_response:
            return self.add_human_touch(ai_response)
        else:
            # Fallback на простые ответы если все API упали
            print("⚠️  Использую fallback ответы")
            fallback_responses = [
                "привет) че как?",
                "ой не знаю что сказать...",
                "занята немного...",
                "ахах смешно)",
                "расскажи что-нибудь)",
                "че молчишь?",
                "кста...",
                "ну как ты?"
            ]
            return random.choice(fallback_responses)

    async def generate_follow_up(self):
        """Дополнительное сообщение через ИИ с fallback"""
        prompts = [
            "Напиши короткое случайное сообщение от девушки-подростка в телеграме",
            "Какое спонтанное сообщение может отправить школьница в чате?",
            "Напиши 'кста' и добавь случайную мысль как у подростка"
        ]
        
        ai_response = await self.generate_with_fallback(random.choice(prompts))
        
        if ai_response:
            return self.add_human_touch(ai_response)
        else:
            return random.choice(["кста...", "а ты?", "ну че?", "😂"])

    def add_human_touch(self, text):
        """Добавляет человечности в текст ИИ"""
        if random.random() < 0.4:
            text = text.lower()
        
        if random.random() < 0.3:
            text = text.replace('.', '..').replace('!', '!!')
            
        if random.random() < 0.5:
            emojis = [" 😊", " 😂", " 🥺", " ❤️", " 👍", " 😅", " 🤔", " 💫"]
            text += random.choice(emojis)
            
        if random.random() < 0.3:
            slang = [" кста", " типо", " как бы", " внатуре", " реально", " ну", " э"]
            text += random.choice(slang)
            
        return text

    async def simulate_typing(self, length):
        """Реалистичное печатание"""
        base_time = length * 0.06
        pauses = random.uniform(0.5, 3.0) if random.random() < 0.5 else 0
        total_time = max(1.5, min(base_time + pauses, 12.0))
        
        print(f"⌨️  Печатаю {length} символов: {total_time:.1f}с")
        await self.client(SetTypingRequest(
            peer=self.active_chat or self.target_id,
            action=SendMessageTypingAction()
        ))
        await asyncio.sleep(total_time)

    async def start_hunt(self):
        """Начало охоты"""
        try:
            await self.client.start()
            print("🔮 Telegram подключен!")
            
            me = await self.client.get_me()
            print(f"🔑 Вошел как: {me.username}")
            
            # Естественное начало с ИИ
            print("🚀 Запускаю естественное знакомство...")
            await asyncio.sleep(random.randint(15, 60))
            
            # Первое сообщение через ИИ с fallback
            opening_prompt = "Напиши первое сообщение от девушки-подростка в телеграме незнакомому парню. Естественно и немного застенчиво:"
            opening_msg = await self.generate_with_fallback(opening_prompt)
            msg_text = opening_msg if opening_msg else "привет) извини что пишу..."
            
            await self.simulate_typing(len(msg_text))
            await self.client.send_message(self.target_id, msg_text)
            print(f"✉️  Первое сообщение: {msg_text}")
            
            # Второе сообщение через паузу
            await asyncio.sleep(random.uniform(2, 8))
            second_prompt = "Напиши второе сообщение после 'привет', где дев представляется и пишет что-то легкое:"
            second_msg = await self.generate_with_fallback(second_prompt)
            second_text = second_msg if second_msg else f"я {self.profile['name']} кста"
            
            # Чистим от повторений "привет"
            if second_text:
                second_text = second_text.replace('Привет', '').replace('привет', '')
            
            await self.simulate_typing(len(second_text))
            await self.client.send_message(self.target_id, second_text)
            print(f"✉️  Второе сообщение: {second_text}")
            
            print("✅ Охота началась! Ожидаю ответа...")
            print("💀 ИИ с ротацией API активирован!")
            
            self.last_message_time = time.time()
            await self.client.run_until_disconnected()
            
        except Exception as e:
            print(f"💥 Ошибка: {e}")

async def main():
    hunter = AbsoluteHunter()
    await hunter.start_hunt()

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    print("🔥 АКТИВАЦИЯ ОХОТНИКА С РОТАЦИЕЙ API...")
    asyncio.run(main())
