import discord
from discord.ext import commands
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import pytz
import random
import aiohttp

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.presences = True

bot = commands.Bot(command_prefix='!', intents=intents)

# IDs الخاصة بالرومات في سيرفرك  
WELCOME_CHANNEL_ID = 1474144731046088715  # ID روم  👋-welcome
GENERAL_CHANNEL_ID = 1479802044133933258  # ID روم 💬-general-chat

# قائمة التحديات المشتركة
CHALLENGES_LIST = [
    "🎯 **تحدي اليوم:** وين تشوف هدف الذهب (XAUUSD) القادم؟ شاركنا شارت التحليل الخاص بك في روم <#trade-ideas> مع ذكر سبب الدخول! 🪙📊",
    "🧠 **تحدي الانضباط:** ما هي أكبر غلطة درتها في التداول هذا الأسبوع وكيفاش تعلمت منها؟ شاركنا تجربتك لكي يستفيد الجميع! 💡",
    "⚖️ **تحدي إدارة المخاطر:** لو كان حسابك 1000$، شحال هي أقصى نسبة مخاطرة مسموحة في الصفقة حسب رأيك؟ وضح السبب! 🛡️",
    "🔍 **تحدي الدعوم والمقاومات:** حدد أهم منطقة عرض أو طلب على فريم الـ 4 ساعات للذهب حالياً وشاركنا نظرتك يا بطل! 📈"
]

@bot.event
async def on_ready():
    activity = discord.Activity(type=discord.ActivityType.watching, name="XAUUSD Charts | ChartHunter")
    await bot.change_presence(activity=activity)
    print(f'البوت الخاص بسيرفر ChartHunter راهو شغال: {bot.user}')

    scheduler = AsyncIOScheduler(timezone=pytz.timezone('Africa/Algiers'))
    
    # 1. إشعارات افتتاح الأسواق أوتوماتيكياً
    scheduler.add_job(send_to_general, 'cron', hour=8, minute=0, args=["🌅 صباح الخير يا صيادين Good morning ChartHunters!\n🔔 **تم افتتاع جلسة لندن الآن.** بالتوفيق لقائدنا أنس ولكل المتداولين في اقتناص فرص الذهب XAUUSD 🪙📈"])
    scheduler.add_job(send_to_general, 'cron', hour=13, minute=30, args=["⚡ **تنبيه سيولة عالية:**\n🔔 **تم افتتاع جلسة نيويورك الآن!** استعدوا للحركة القوية على الذهب والفوركس 🚀📉"])
    
    # =========================================================================
    # 2. جدول الأخبار الاقتصادية الأسبوعي
    # =========================================================================
    scheduler.add_job(send_to_general, 'cron', day_of_week='mon', hour=13, minute=0, 
                      args=["⚠️ **تنبيه أخبار الإثنين (بعد 30 دقيقة):** ترقبوا بيانات اقتصادية بداية الأسبوع على الذهب والفوركس. الحذر واجب! 🪙"])

    scheduler.add_job(send_to_general, 'cron', day_of_week='tue', hour=13, minute=0, 
                      args=["⚠️ **تنبيه أخبار الثلاثاء (بعد 30 دقيقة):** توخي الحذر، جلسة الولايات المتحدة تحمل بيانات هامّة مؤثرة على XAUUSD. 📉"])

    scheduler.add_job(send_to_general, 'cron', day_of_week='wed', hour=13, minute=0, 
                      args=["⚠️ **تنبيه هام جداً (بعد 30 دقيقة):** بيانات اقتصادية كبرى في الطريق! أمنوا صفقاتكم يا صيادين ChartHunter. 📉🪙"])

    scheduler.add_job(send_to_general, 'cron', day_of_week='thu', hour=13, minute=30, 
                      args=["⚠️ **تنبيه طلبات الإعانة (بعد 30 دقيقة):** بيانات البطالة الأمريكية على الأبواب، تحرك قوي متوقع على الذهب! ⚡"])

    scheduler.add_job(send_to_general, 'cron', day_of_week='fri', hour=13, minute=0, 
                      args=["🔥 **تنبيه زلزال الأسواق (بعد 30 دقيقة):** تقرير الوظائف أو بيانات نهاية الأسبوع قادمة! الذهب راح يشهد حركة جنونية. 🚀📈"])

    # 🚨 تنبيه إغلاق السوق الأسبوعي (يوم الجمعة على الساعة 21:30)
    scheduler.add_job(send_to_general, 'cron', day_of_week='fri', hour=21, minute=30, 
                      args=["🚨 **تنبيه هام جداً (باقي 30 دقيقة على إغلاق السوق الأسبوعي):** يرجى من الجميع تفقد صفقاتكم، إغلاق ما يلزم، وتأمين ما تبقى لحمايتها من الفجوات السعرية (Gaps). ويكند سعيد ومريح للجميع! 🪙🏁"])

    # 📓 تذكير مفكرة المتداول أوتوماتيكياً (يوم الجمعة على الساعة 23:00 ليلاً بعد إغلاق السوق بساعة)
    scheduler.add_job(send_to_general, 'cron', day_of_week='fri', hour=23, minute=0, 
                      args=["📓 **تذكير مفكرة المتداول (Trading Journal):**\nانتهى أسبوع التداول يا صيادين ChartHunter! لا تنسوا فتح دفاتر ملاحظاتكم، تسجيل الصفقات الناجحة والخاسرة، وتدوين الأخطاء لتجنبها في الأسبوع القادم. التدوين هو سر الاحتراف والتطور! ✍️🧠"])

    # يوم الأحد (تذكير نهاية الأسبوع)
    scheduler.add_job(send_to_general, 'cron', day_of_week='sun', hour=21, minute=0, 
                      args=["🌙 **تذكير أسبوعي:** عطلة نهاية أسبوع سعيدة للجميع. استعدوا نفسياً وراجعوا شارتاتكم لتحضير أسبوع تداولي أخضر جديد! 👑"])

    # =========================================================================
    # 3. تنبيه إغلاق السوق اليومي (من الإثنين إلى الجمعة على الساعة 21:30 ليلاً)
    # =========================================================================
    scheduler.add_job(send_to_general, 'cron', day_of_week='mon,tue,wed,thu,fri', hour=21, minute=30, 
                      args=["🌙 **تنبيه إغلاق السوق اليومي:** اقتربنا من نهاية جلسات اليوم، يرجى تفقد صفقاتكم وتأمينها يا صيادين ChartHunter! 📉"])

    # =========================================================================
    # 4. التحدي اليومي الأوتوماتيكي في الـ General Chat (كل يوم على الساعة 10:00 صباحاً)
    # =========================================================================
    scheduler.add_job(send_daily_challenge_auto, 'cron', hour=10, minute=0)

    scheduler.start()

async def send_to_general(message_text):
    channel = bot.get_channel(GENERAL_CHANNEL_ID)
    if channel:
        await channel.send(message_text)

async def send_daily_challenge_auto():
    channel = bot.get_channel(GENERAL_CHANNEL_ID)
    if channel:
        embed = discord.Embed(
            title="⚔️ ركن التحدي اليومي لمتداولي ChartHunter",
            description=random.choice(CHALLENGES_LIST),
            color=0x1E90FF
        )
        embed.set_footer(text="شاركوا بتحليلاتكم وأثبتوا جدارتكم في اقتناص الفرص!")
        await channel.send(embed=embed)

# الترحيب بالأعضاء الجدد
@bot.event
async def on_member_join(member):
    channel = bot.get_channel(WELCOME_CHANNEL_ID) 
    if channel:
        embed = discord.Embed(
            title="✨ أهلاً بك في عائلة ChartHunter! 🪙",
            description=f"مرحباً بك يا {member.mention} في السيرفر الرسمي الخاص بخبير التداول **أنس**.\n\n"
                        f"🎯 **توجيهات سريعة للبداية:**\n"
                        f"• اطلع على القوانين في روم <#rules>\n"
                        f"• تابع التحليلات في <#chart-analysis>\n"
                        f"• شاركنا أفكارك في <#trade-ideas>\n\n"
                        f"نتمنى لك أوقات ممتعة وصفقات خضراء مربحة معنا في الذهب والفوركس! 🚀📈",
            color=0xFFD700
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.set_footer(text="ChartHunter Trading Community")
        await channel.send(embed=embed)

# IDs القنوات الصوتية الأربع الخاصة بالبث 
VOICE_CHANNELS_IDS = [
    1474144731046088723,  # trading lounge ID 
    1474144731331039384,  # live analysis ID 
    1479788584063078441,  # live trading ID 
    1479806784385454265   # education-live ID   
]

# تنبيه الستريم أوتوماتيكياً
@bot.event
async def on_voice_state_update(member, before, after):
    # نتحقق إذا كان العضو دخل لإحدى القنوات الأربع المحددة وكان يبث (Streaming)
    if after.channel and after.channel.id in VOICE_CHANNELS_IDS:
        # نتحقق إذا كان العضو يقوم ببث مرئي (Stream) أو شاشة
        if after.self_stream or any(activity.type == discord.ActivityType.streaming for activity in member.activities):
            channel = bot.get_channel(GENERAL_CHANNEL_ID)
            if channel:
                stream_url = "رابط البث غير متوفر"
                for activity in member.activities:
                    if activity.type == discord.ActivityType.streaming and hasattr(activity, 'url'):
                        stream_url = activity.url
                
                embed = discord.Embed(
                    title="🔴 بث مباشر جديد بدأ الآن!",
                    description=f"الأخ والصديق **{member.name}** فتح بثاً مباشراً في القناة الصوتية **{after.channel.name}**!\n\n"
                                f"🔗 **رابط الالتحاق:** [اضغط هنا للدخول للسيرفر والقناة]({stream_url})\n\n"
                                f"التحقوا بالروم الصوتي لكي لا تفوتكم التحليلات الحية للذهب والفوركس! 📉📈",
                    color=0xFF0000
                )
                await channel.send(embed=embed)

# أمر سعر الذهب اللحظي (!gold)
@bot.command(name='gold')
async def get_gold_price(ctx):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.coingecko.com/api/v3/simple/price?ids=tether-gold&vs_currencies=usd") as response:
                if response.status == 200:
                    data = await response.json()
                    gold_price = data.get("tether-gold", {}).get("usd", "غير متوفر حالياً")
                    embed = discord.Embed(
                        title="🪙 الأسعار الفورية للذهب (XAUUSD)",
                        description=f"السعر الحالي المقدر للأونصة: **${gold_price}**",
                        color=0xFFD700
                    )
                    embed.set_footer(text="ChartHunter Live Ticker")
                    await ctx.send(embed=embed)
    except:
        await ctx.send("⚠️ تعذر جلب السعر حالياً.")

# أمر الأخبار الاقتصادية الثابتة (!news)
@bot.command(name='news')
async def trading_news_alert(ctx):
    embed = discord.Embed(
        title="⚠️ أجندة الأخبار الاقتصادية الهامة للذهب",
        description="تذكير لأعضاء ChartHunter بأهم الأخبار المؤثرة على سوق الفوركس والذهب:\n\n"
                    "• **مؤشر أسعار المستهلكين (CPI):** يحدد قوة التضخم.\n"
                    "• **تقرير الوظائف (NFP):** يحدث زلزال في حركة الذهب أول جمعة من كل شهر.\n"
                    "• **أسعار الفائدة (FOMC):** المحرك الأساسي الأقوى.\n\n"
                    "💡 *نصيحة أنس:* تجنب فتح صفقات كبرى وقت صدور هذه الأخبار!",
        color=0xFF4500
    )
    await ctx.send(embed=embed)

# أمر التحدي اليومي اليدوي (!challenge)
@bot.command(name='challenge')
async def daily_challenge_command(ctx):
    embed = discord.Embed(
        title="⚔️ ركن التحدي اليومي لمتداولي ChartHunter",
        description=random.choice(CHALLENGES_LIST),
        color=0x1E90FF
    )
    embed.set_footer(text="شاركو بتحليلاتكم وأثبتو جدارتكم في اقتناص الفرص!")
    await ctx.send(embed=embed)

# أمر مفكرة المتداول اليدوي (!journal)
@bot.command(name='journal')
async def trading_journal_command(ctx):
    embed = discord.Embed(
        title="📓 ركن مفكرة المتداول (Trading Journal)",
        description="التداول بدون مفكرة هو طريقتك الخاصة لتكرار نفس الأخطاء! إليك نصيحة أنس لبناء مفكرة ناجحة:\n\n"
                    "• **سجل كل صفقة:** نقطة الدخول، الهدف، وقف الخسارة، وسبب الدخول.\n"
                    "• **الجانب النفسي:** كيف كانت حالتك العاطفية أثناء الصفقة؟ (طمع، خوف، انضباط).\n"
                    "• **التقييم الأسبوعي:** راجع صفقاتك كل جمعة لتعرف نقاط القوة ونقاط الضعف.\n\n"
                    "💡 *اجعل مفكرتك رفيقك الدائم نحو الاحتراف يا بطل! 📈*",
        color=0x4682B4
    )
    embed.set_footer(text="ChartHunter Trading Journal System")
    await ctx.send(embed=embed)

# أمر قاعة أساطير سيرفر ChartHunter (!legend) - تحية خاصة لأنس 👑
@bot.command(name='legend')
async def anas_legend_tribute(ctx):
    embed = discord.Embed(
        title="🏛️ قاعة أساطير سيرفر ChartHunter",
        description="قصة نجاح صاغها الصبر، التحليل، وحب الأسواق المالية...\n\n"
                    "👑 **مؤسس وقائد السيرفر:** أنس\n"
                    "🪙 **التخصص:** قناص الذهب (XAUUSD) والفوركس بامتياز.\n\n"
                    "> *\"ليست العبرة أن تملك شارت، العبرة أن تفهم نفسية السوق وتصطاد الفرصة في وقتها المناسب.. هكذا يعلمنا أنس كل يوم.\"*\n\n"
                    "شكراً لك يا أخي على كل لحظة تعب وسهر باش تمد القيمة للأعضاء وتحميهم في صفقاتهم. هذا البوت صممه شخص قدر مجهودك وبغى يخلّي بصمتك خالدة هنا! 🚀💙",
        color=0xFFD700
    )
    embed.set_footer(text="صُمم هذا السيرفر والبوت بكل حب وتقدير لأنس | ChartHunter 2026")
    await ctx.send(embed=embed)

# حاسبة المخاطر (!risk 1000 2)
@bot.command(name='risk')
async def risk_calculator(ctx, capital: float, risk_percentage: float):
    if risk_percentage > 5:
        await ctx.send("⚠️ تحذير: نسبة مخاطرة عالية جداً! يفضل ألا تتجاوز 1% إلى 2% لحماية محفظتك يا بطل.")
        return
    risk_amount = (capital * risk_percentage) / 100
    embed = discord.Embed(
        title="🧮 حاسبة المخاطر وإدارة رأس المال",
        description="أداة سريعة لحماية حسابك وتحديد حجم خسارتك المحتملة:",
        color=0x00FF00
    )
    embed.add_field(name="💰 رأس المال الإجمالي", value=f"{capital}$", inline=True)
    embed.add_field(name="📊 نسبة المخاطرة", value=f"{risk_percentage}%", inline=True)
    embed.add_field(name="❌ أقصى مبلغ مسموح بخياره", value=f"**{risk_amount}$**", inline=False)
    await ctx.send(embed=embed)

@bot.command(name='quote')
async def trading_quote(ctx):
    quotes = [
        "\"المفتاح الرئيسي للتداول الناجح هو الانضباط العاطفي وإدارة المخاطر.\" - مارك داغلاس",
        "\"الهدف من المتداول الناجح هو التداول بشكل صحيح، وليس جني الأموال فقط.\" - ألكسندر إلدر",
        "\"السوق عبارة عن جهاز تحويل الأموال من غير المتشككين إلى الصبورين.\" - وارن بافيت",
        "\"اتبع تحليل أنس في ChartHunter بحذر، والتزم بخطتك ولا تغامر بكل رصيدك! 🪙📈\""
    ]
    embed = discord.Embed(title="💡 حكمة أو نصيحة تداول", description=random.choice(quotes), color=0xFFD700)
    await ctx.send(embed=embed)

@bot.command(name='anas')
async def anas_tribute(ctx):
    embed = discord.Embed(
        title="👑 تحية لقائد ChartHunter: أنس",
        description="شكراً ليك على تحليلاتك الدقيقة ومجهوداتك الجبارة في تحليل الذهب (XAUUSD) والفوركس. راك ديما في العالي 💪📈",
        color=0xFFD700
    )
    embed.set_footer(text="Best ChartHunter & Analyst")
    await ctx.send(embed=embed)

# ⚠️    (Token) الخاص بـ Bot Discord   
bot.run('YOUR_BOT_TOKEN')