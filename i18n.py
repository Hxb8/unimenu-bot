#!/usr/bin/env python3
"""Localization for unimenu. Arabic (default), English, French."""
import config

TEXT: dict[str, dict[str, str]] = {
    # ===================================================================== AR
    "ar": {
        "brand": "UniMenu",
        "welcome_title": "👋 أهلاً بك في <b>UniMenu</b>",
        "welcome_body": (
            "رفيقك الذكي لحجز وجبات الجامعة — بسهولة وأمان.\n\n"
            "✨ <b>لماذا UniMenu؟</b>\n"
            "• 🍽 احجز الفطور والغداء والعشاء في مطاعم جامعتك.\n"
            "• ⚡ <b>احجز في أي وقت — حتى في نفس اليوم!</b>\n"
            "   لا انتظار، ولا قاعدة الـ 24 ساعة.\n"
            "• 📅 تابع حجوزاتك وألغِ ما لا تحتاجه.\n"
            "• 🏫 اكتشف المطاعم المتاحة ووجباتها.\n"
            "• 🌐 واجهة بثلاث لغات: العربية، الإنجليزية، الفرنسية.\n\n"
            "🔒 <b>خصوصيتك أولاً:</b> لا نخزّن كلمة مرورك ولا جلستك.\n"
            "تُستخدم مرة واحدة وتبقى في الذاكرة فقط.\n\n"
            "ابدأ الآن بتسجيل الدخول 👇"
        ),
        "welcome_back": "👋 أهلاً بعودتك، <b>{name}</b>!",
        "menu_title": "🏠 <b>القائمة الرئيسية</b>\n\nماذا تريد أن تفعل؟",
        "btn_login": "🔐 تسجيل الدخول",
        "btn_book": "🍽 حجز وجبة",
        "btn_res": "📅 حجوزاتي",
        "btn_rest": "🏫 المطاعم",
        "btn_settings": "⚙️ الإعدادات",
        "btn_about": "ℹ️ حول",
        "btn_logout": "🚪 تسجيل الخروج",
        "btn_broadcast": "📢 إرسال إعلان",
        "btn_back": "« رجوع",
        "btn_menu": "🏠 القائمة",
        "btn_cancel": "« إلغاء",
        "ask_matricule": "🔐 <b>تسجيل الدخول</b>\n\nأرسل رقم التسجيل (الماتريكول).",
        "ask_password": (
            "🔑 أرسل كلمة المرور.\n\n"
            "🛡 سنحذف رسالتك فور استخدامها، ولن نخزّن كلمة المرور إطلاقاً."
        ),
        "ask_mfa": "🔢 أدخل رمز التحقق الثنائي (6 أرقام).",
        "logging_in": "⏳ جارٍ تسجيل الدخول…",
        "login_ok": "✅ تم تسجيل الدخول بنجاح.",
        "login_fail": "❌ فشل تسجيل الدخول. تحقّق من بياناتك وحاول مجدداً.",
        "mfa_fail": "❌ رمز التحقق غير صحيح. حاول مرة أخرى.",
        "session_expired": "🔒 انتهت جلستك. يرجى تسجيل الدخول من جديد.",
        "not_logged_in": "🔐 سجّل الدخول أولاً للوصول إلى هذه الميزة.",
        "choose_meal": "🍽 <b>اختر الوجبة</b>",
        "choose_date": "📅 <b>اختر التاريخ</b>",
        "choose_restaurant": "🏫 <b>اختر المطعم</b>",
        "no_restaurants": "لا توجد مطاعم تقدّم هذه الوجبة.",
        "confirm_title": "🧾 <b>تأكيد الحجز</b>\n",
        "confirm_body": "الوجبة: <b>{meal}</b>\nالتاريخ: <b>{date}</b>{bypass}\nالمطعم: {depot}",
        "bypass_tag": "\n⚡ <i>حجز نفس اليوم — متاح الآن</i>",
        "confirm_yes": "✅ تأكيد الحجز",
        "booking_in_progress": "⏳ جارٍ تنفيذ الحجز…",
        "booking_ok": "✅ <b>تم الحجز بنجاح!</b>",
        "booking_fail": "⚠️ <b>لم يكتمل الحجز</b>",
        "booking_detail_line": "{date} — {meal}\n🏫 {depot}",
        "bypass_used": "\n\n⚡ تم الحجز في نفس اليوم بنجاح.",
        "booking_state_lost": "انتهت صلاحية الخطوات. ابدأ من جديد.",
        "res_title": "📅 <b>حجوزاتي</b>",
        "no_reservations": "لا توجد لديك حجوزات حالياً.",
        "res_line": "• #{id} — {date} — {meal}\n  🏫 {depot}{locked}",
        "locked_tag": " 🔒",
        "cancel_btn": "🗑 إلغاء #{id}",
        "cancel_ok": "✅ تم إلغاء الحجز #{id}.",
        "cancel_fail": "❌ تعذّر إلغاء الحجز #{id}.",
        "cancel_locked": "🔒 لا يمكن إلغاء هذا الحجز في الوقت الحالي.",
        "rest_title": "🏫 <b>المطاعم</b>",
        "rest_line": "{flags}  #{id}  {name}",
        "settings_title": "⚙️ <b>الإعدادات</b>\n\nاختر لغة الواجهة:",
        "lang_set": "✅ تم تغيير اللغة إلى <b>{lang}</b>.",
        "about_title": "ℹ️ <b>حول UniMenu</b>",
        "about_body": (
            "UniMenu أداة ذكية تساعد طلبة الجامعة على إدارة حجوزات الوجبات بسهولة.\n\n"
            "🔒 <b>التزامنا بالخصوصية:</b>\n"
            "• لا نحفظ كلمة المرور إطلاقاً.\n"
            "• لا نحفظ جلسة الدخول على القرص؛ تبقى في الذاكرة وتُحذف عند الخروج "
            "أو إعادة التشغيل.\n"
            "• لا نشارك بياناتك مع أي طرف ثالث.\n\n"
            "⚡ ميزة الحجز في نفس اليوم تعتمد على واجهة الجامعة وقد تتغيّر. "
            "استخدم الأداة بمسؤولية واحترام قوانين جامعتك."
        ),
        "logout_ok": "🚪 تم تسجيل الخروج، وحُذفت جلستك من الذاكرة.",
        "admin_only": "⛔ هذا الأمر متاح للمشرف فقط.",
        "broadcast_prompt": (
            "📢 <b>إرسال إعلان</b>\n\n"
            "أرسل نص الإعلان الذي تريد نشره لجميع المستخدمين."
        ),
        "broadcast_preview": (
            "📢 <b>معاينة الإعلان</b>\n\n{text}\n\n"
            "👥 سيُرسل إلى <b>{n}</b> مستخدم."
        ),
        "broadcast_send": "✅ إرسال الآن",
        "broadcast_cancel": "« إلغاء",
        "broadcast_sending": "⏳ جارٍ الإرسال… ({done}/{total})",
        "broadcast_done": "✅ اكتمل الإرسال.\nنجح: <b>{ok}</b> — فشل: <b>{fail}</b>",
        "broadcast_empty": "لا يوجد مستخدمون بعد.",
        "broadcast_aborted": "تم إلغاء الإعلان.",
        "generic_error": "حدث خطأ غير متوقع. حاول مجدداً.",
        "api_error": "خطأ في الخدمة (HTTP {status}). حاول لاحقاً.",
        "help_title": "📖 <b>المساعدة</b>",
        "help_body": (
            "<b>الأوامر المتاحة:</b>\n"
            "/start — القائمة الرئيسية\n"
            "/login — تسجيل الدخول\n"
            "/logout — تسجيل الخروج\n"
            "/settings — الإعدادات واللغة\n"
            "/about — حول المنصة والخصوصية\n"
            "/help — هذه المساعدة\n\n"
            "⚡ يمكنك الحجز في نفس اليوم وفي أي وقت — دون انتظار 24 ساعة."
        ),
        "cancelled": "تم الإلغاء.",
        "meal_1": "الفطور",
        "meal_2": "الغداء",
        "meal_3": "العشاء",
        "date_today": "اليوم",
        "date_tomorrow": "غداً",
        "date_plus2": "بعد يومين",
        "date_plus3": "بعد 3 أيام",
        "today_tag": " ⚡",
        "privacy_badge": "🔒 خصوصية كاملة",
    },
    # ===================================================================== EN
    "en": {
        "brand": "UniMenu",
        "welcome_title": "👋 Welcome to <b>UniMenu</b>",
        "welcome_body": (
            "Your smart companion for booking campus meals — simple and secure.\n\n"
            "✨ <b>Why UniMenu?</b>\n"
            "• 🍽 Book breakfast, lunch and dinner at your university restaurants.\n"
            "• ⚡ <b>Book any time — even the same day!</b>\n"
            "   No waiting, no 24-hour rule.\n"
            "• 📅 View your reservations and cancel what you don't need.\n"
            "• 🏫 Discover available restaurants and their meals.\n"
            "• 🌐 Three languages: Arabic, English, French.\n\n"
            "🔒 <b>Your privacy first:</b> we never store your password or session.\n"
            "Used once, kept in memory only.\n\n"
            "Get started by logging in 👇"
        ),
        "welcome_back": "👋 Welcome back, <b>{name}</b>!",
        "menu_title": "🏠 <b>Main menu</b>\n\nWhat would you like to do?",
        "btn_login": "🔐 Log in",
        "btn_book": "🍽 Book a meal",
        "btn_res": "📅 My reservations",
        "btn_rest": "🏫 Restaurants",
        "btn_settings": "⚙️ Settings",
        "btn_about": "ℹ️ About",
        "btn_logout": "🚪 Log out",
        "btn_broadcast": "📢 Broadcast",
        "btn_back": "« Back",
        "btn_menu": "🏠 Menu",
        "btn_cancel": "« Cancel",
        "ask_matricule": "🔐 <b>Log in</b>\n\nSend your registration number (matricule).",
        "ask_password": (
            "🔑 Send your password.\n\n"
            "🛡 Your message is deleted right after use, and your password is never stored."
        ),
        "ask_mfa": "🔢 Enter your two-factor code (6 digits).",
        "logging_in": "⏳ Logging in…",
        "login_ok": "✅ Logged in successfully.",
        "login_fail": "❌ Login failed. Check your details and try again.",
        "mfa_fail": "❌ Invalid code. Please try again.",
        "session_expired": "🔒 Your session expired. Please log in again.",
        "not_logged_in": "🔐 Please log in first to use this feature.",
        "choose_meal": "🍽 <b>Choose a meal</b>",
        "choose_date": "📅 <b>Choose a date</b>",
        "choose_restaurant": "🏫 <b>Choose a restaurant</b>",
        "no_restaurants": "No restaurant serves this meal.",
        "confirm_title": "🧾 <b>Confirm booking</b>\n",
        "confirm_body": "Meal: <b>{meal}</b>\nDate: <b>{date}</b>{bypass}\nRestaurant: {depot}",
        "bypass_tag": "\n⚡ <i>Same-day booking — available now</i>",
        "confirm_yes": "✅ Confirm booking",
        "booking_in_progress": "⏳ Booking…",
        "booking_ok": "✅ <b>Booked successfully!</b>",
        "booking_fail": "⚠️ <b>Booking not completed</b>",
        "booking_detail_line": "{date} — {meal}\n🏫 {depot}",
        "bypass_used": "\n\n⚡ Same-day booking succeeded.",
        "booking_state_lost": "This step expired. Please start again.",
        "res_title": "📅 <b>My reservations</b>",
        "no_reservations": "You have no reservations yet.",
        "res_line": "• #{id} — {date} — {meal}\n  🏫 {depot}{locked}",
        "locked_tag": " 🔒",
        "cancel_btn": "🗑 Cancel #{id}",
        "cancel_ok": "✅ Reservation #{id} cancelled.",
        "cancel_fail": "❌ Could not cancel reservation #{id}.",
        "cancel_locked": "🔒 This reservation cannot be cancelled at this time.",
        "rest_title": "🏫 <b>Restaurants</b>",
        "rest_line": "{flags}  #{id}  {name}",
        "settings_title": "⚙️ <b>Settings</b>\n\nChoose your interface language:",
        "lang_set": "✅ Language changed to <b>{lang}</b>.",
        "about_title": "ℹ️ <b>About UniMenu</b>",
        "about_body": (
            "UniMenu is a smart tool that helps students manage their campus meal "
            "reservations with ease.\n\n"
            "🔒 <b>Our privacy commitment:</b>\n"
            "• We never store your password.\n"
            "• We never store your session on disk; it stays in memory and is erased "
            "on logout or restart.\n"
            "• We never share your data with third parties.\n\n"
            "⚡ Same-day booking relies on the university interface and may change. "
            "Use the tool responsibly and respect your institution's rules."
        ),
        "logout_ok": "🚪 Logged out. Your session was erased from memory.",
        "admin_only": "⛔ This command is for the administrator only.",
        "broadcast_prompt": (
            "📢 <b>Broadcast</b>\n\n"
            "Send the announcement text you want to deliver to all users."
        ),
        "broadcast_preview": (
            "📢 <b>Announcement preview</b>\n\n{text}\n\n"
            "👥 Will be sent to <b>{n}</b> users."
        ),
        "broadcast_send": "✅ Send now",
        "broadcast_cancel": "« Cancel",
        "broadcast_sending": "⏳ Sending… ({done}/{total})",
        "broadcast_done": "✅ Broadcast finished.\nSent: <b>{ok}</b> — Failed: <b>{fail}</b>",
        "broadcast_empty": "No users yet.",
        "broadcast_aborted": "Broadcast cancelled.",
        "generic_error": "Something went wrong. Please try again.",
        "api_error": "Service error (HTTP {status}). Please try later.",
        "help_title": "📖 <b>Help</b>",
        "help_body": (
            "<b>Available commands:</b>\n"
            "/start — main menu\n"
            "/login — log in\n"
            "/logout — log out\n"
            "/settings — settings and language\n"
            "/about — about and privacy\n"
            "/help — this help\n\n"
            "⚡ You can book the same day, at any time — no 24-hour wait."
        ),
        "cancelled": "Cancelled.",
        "meal_1": "Breakfast",
        "meal_2": "Lunch",
        "meal_3": "Dinner",
        "date_today": "Today",
        "date_tomorrow": "Tomorrow",
        "date_plus2": "In 2 days",
        "date_plus3": "In 3 days",
        "today_tag": " ⚡",
        "privacy_badge": "🔒 Full privacy",
    },
    # ===================================================================== FR
    "fr": {
        "brand": "UniMenu",
        "welcome_title": "👋 Bienvenue sur <b>UniMenu</b>",
        "welcome_body": (
            "Votre compagnon intelligent pour réserver les repas du campus — "
            "simple et sécurisé.\n\n"
            "✨ <b>Pourquoi UniMenu ?</b>\n"
            "• 🍽 Réservez petit-déjeuner, déjeuner et dîner dans les restaurants "
            "de votre université.\n"
            "• ⚡ <b>Réservez à tout moment — même le jour même !</b>\n"
            "   Sans attente, sans règle des 24 heures.\n"
            "• 📅 Consultez vos réservations et annulez celles inutiles.\n"
            "• 🏫 Découvrez les restaurants disponibles et leurs repas.\n"
            "• 🌐 Trois langues : arabe, anglais, français.\n\n"
            "🔒 <b>Votre vie privée d'abord :</b> nous ne stockons jamais votre mot "
            "de passe ni votre session. Utilisés une seule fois, gardés en mémoire.\n\n"
            "Commencez en vous connectant 👇"
        ),
        "welcome_back": "👋 Bon retour, <b>{name}</b> !",
        "menu_title": "🏠 <b>Menu principal</b>\n\nQue souhaitez-vous faire ?",
        "btn_login": "🔐 Se connecter",
        "btn_book": "🍽 Réserver un repas",
        "btn_res": "📅 Mes réservations",
        "btn_rest": "🏫 Restaurants",
        "btn_settings": "⚙️ Paramètres",
        "btn_about": "ℹ️ À propos",
        "btn_logout": "🚪 Se déconnecter",
        "btn_broadcast": "📢 Diffuser",
        "btn_back": "« Retour",
        "btn_menu": "🏠 Menu",
        "btn_cancel": "« Annuler",
        "ask_matricule": "🔐 <b>Connexion</b>\n\nEnvoyez votre numéro d'inscription (matricule).",
        "ask_password": (
            "🔑 Envoyez votre mot de passe.\n\n"
            "🛡 Votre message est supprimé après usage, et le mot de passe n'est jamais stocké."
        ),
        "ask_mfa": "🔢 Saisissez votre code de vérification (6 chiffres).",
        "logging_in": "⏳ Connexion…",
        "login_ok": "✅ Connexion réussie.",
        "login_fail": "❌ Échec de la connexion. Vérifiez vos informations et réessayez.",
        "mfa_fail": "❌ Code invalide. Veuillez réessayer.",
        "session_expired": "🔒 Votre session a expiré. Veuillez vous reconnecter.",
        "not_logged_in": "🔐 Connectez-vous d'abord pour utiliser cette fonction.",
        "choose_meal": "🍽 <b>Choisissez un repas</b>",
        "choose_date": "📅 <b>Choisissez une date</b>",
        "choose_restaurant": "🏫 <b>Choisissez un restaurant</b>",
        "no_restaurants": "Aucun restaurant ne sert ce repas.",
        "confirm_title": "🧾 <b>Confirmer la réservation</b>\n",
        "confirm_body": "Repas : <b>{meal}</b>\nDate : <b>{date}</b>{bypass}\nRestaurant : {depot}",
        "bypass_tag": "\n⚡ <i>Réservation le jour même — disponible</i>",
        "confirm_yes": "✅ Confirmer",
        "booking_in_progress": "⏳ Réservation…",
        "booking_ok": "✅ <b>Réservation réussie !</b>",
        "booking_fail": "⚠️ <b>Réservation non aboutie</b>",
        "booking_detail_line": "{date} — {meal}\n🏫 {depot}",
        "bypass_used": "\n\n⚡ Réservation le jour même réussie.",
        "booking_state_lost": "Cette étape a expiré. Recommencez.",
        "res_title": "📅 <b>Mes réservations</b>",
        "no_reservations": "Vous n'avez aucune réservation.",
        "res_line": "• #{id} — {date} — {meal}\n  🏫 {depot}{locked}",
        "locked_tag": " 🔒",
        "cancel_btn": "🗑 Annuler #{id}",
        "cancel_ok": "✅ Réservation #{id} annulée.",
        "cancel_fail": "❌ Impossible d'annuler la réservation #{id}.",
        "cancel_locked": "🔒 Cette réservation ne peut pas être annulée pour le moment.",
        "rest_title": "🏫 <b>Restaurants</b>",
        "rest_line": "{flags}  #{id}  {name}",
        "settings_title": "⚙️ <b>Paramètres</b>\n\nChoisissez la langue de l'interface :",
        "lang_set": "✅ Langue changée en <b>{lang}</b>.",
        "about_title": "ℹ️ <b>À propos d'UniMenu</b>",
        "about_body": (
            "UniMenu est un outil intelligent qui aide les étudiants à gérer "
            "facilement leurs réservations de repas.\n\n"
            "🔒 <b>Notre engagement de confidentialité :</b>\n"
            "• Nous ne stockons jamais votre mot de passe.\n"
            "• Nous ne stockons jamais votre session sur disque ; elle reste en "
            "mémoire et est effacée à la déconnexion ou au redémarrage.\n"
            "• Nous ne partageons jamais vos données avec des tiers.\n\n"
            "⚡ La réservation le jour même dépend de l'interface universitaire et "
            "peut changer. Utilisez l'outil de manière responsable."
        ),
        "logout_ok": "🚪 Déconnecté. Votre session a été effacée de la mémoire.",
        "admin_only": "⛔ Cette commande est réservée à l'administrateur.",
        "broadcast_prompt": (
            "📢 <b>Diffusion</b>\n\n"
            "Envoyez le texte de l'annonce à diffuser à tous les utilisateurs."
        ),
        "broadcast_preview": (
            "📢 <b>Aperçu de l'annonce</b>\n\n{text}\n\n"
            "👥 Sera envoyée à <b>{n}</b> utilisateurs."
        ),
        "broadcast_send": "✅ Envoyer",
        "broadcast_cancel": "« Annuler",
        "broadcast_sending": "⏳ Envoi… ({done}/{total})",
        "broadcast_done": "✅ Diffusion terminée.\nEnvoyés : <b>{ok}</b> — Échecs : <b>{fail}</b>",
        "broadcast_empty": "Aucun utilisateur pour le moment.",
        "broadcast_aborted": "Diffusion annulée.",
        "generic_error": "Une erreur est survenue. Réessayez.",
        "api_error": "Erreur du service (HTTP {status}). Réessayez plus tard.",
        "help_title": "📖 <b>Aide</b>",
        "help_body": (
            "<b>Commandes :</b>\n"
            "/start — menu principal\n"
            "/login — se connecter\n"
            "/logout — se déconnecter\n"
            "/settings — paramètres et langue\n"
            "/about — à propos et confidentialité\n"
            "/help — cette aide\n\n"
            "⚡ Vous pouvez réserver le jour même, à tout moment — sans attente de 24 h."
        ),
        "cancelled": "Annulé.",
        "meal_1": "Petit-déjeuner",
        "meal_2": "Déjeuner",
        "meal_3": "Dîner",
        "date_today": "Aujourd'hui",
        "date_tomorrow": "Demain",
        "date_plus2": "Dans 2 jours",
        "date_plus3": "Dans 3 jours",
        "today_tag": " ⚡",
        "privacy_badge": "🔒 Confidentialité totale",
    },
}


def t(locale: str, key: str, **kw) -> str:
    """Translate `key` into `locale`, with Arabic fallback and optional formatting."""
    if locale not in TEXT:
        locale = config.DEFAULT_LANG
    s = TEXT.get(locale, {}).get(key)
    if s is None:
        s = TEXT[config.DEFAULT_LANG].get(key, key)
    if kw:
        try:
            s = s.format(**kw)
        except Exception:
            pass
    return s
