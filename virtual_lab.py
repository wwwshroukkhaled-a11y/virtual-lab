"""
مشروع المختبر الافتراضي (Virtual Lab) - Back-end & Front-end
المتطلبات: تثبيت مكتبة Flask عبر الأمر التالي في الـ Terminal:
pip install flask
"""

from flask import Flask, render_template_string, request, jsonify
import math

app = Flask(__name__)

# ==========================================
# 1. الواجهة الأمامية (Front-end: HTML/CSS/JS)
# ==========================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>المختبر الافتراضي التفاعلي | Virtual Lab</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
        body { font-family: 'Cairo', sans-serif; background-color: #0f172a; color: #f8fafc; }
        .glass-card {
            background: rgba(30, 41, 59, 0.7);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .liquid-transition { transition: all 0.5s ease-in-out; }
    </style>
</head>
<body class="min-h-screen flex flex-col">

    <!-- الشريط العلوي (Navbar) -->
    <nav class="glass-card sticky top-0 z-50 px-6 py-4 flex justify-between items-center">
        <div class="flex items-center gap-3">
            <span class="text-3xl">🧪</span>
            <h1 class="text-2xl font-bold bg-gradient-to-l from-cyan-400 to-blue-500 bg-clip-text text-transparent">
                المختبر الافتراضي (Virtual Lab)
            </h1>
        </div>
        <div class="flex gap-2">
            <button onclick="switchTab('physics')" id="btn-physics" class="px-4 py-2 rounded-lg bg-blue-600 text-white font-semibold transition">
                ⚡ مختبر الفيزياء (قانون أوم)
            </button>
            <button onclick="switchTab('chemistry')" id="btn-chemistry" class="px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-200 font-semibold transition">
                🧬 مختبر الكيمياء (معايرة الحموضة)
            </button>
        </div>
    </nav>

    <!-- المحتوى الرئيسي -->
    <main class="flex-grow container mx-auto px-4 py-8 max-w-5xl">

        <!-- تجربة الفيزياء: قانون أوم -->
        <section id="tab-physics" class="glass-card rounded-2xl p-6 md:p-8 shadow-2xl">
            <div class="border-b border-slate-700 pb-4 mb-6">
                <h2 class="text-2xl font-bold text-cyan-400">تجربة 1: محاكاة الدائرة الكهربائية (قانون أوم)</h2>
                <p class="text-slate-400 text-sm mt-1">قم بتغيير قيمة الجهد الكهربائي (V) والمقاومة (R) لملاحظة تغير شدة التيار (I) والقدرة الكهربائية (P) في الخادم.</p>
            </div>

            <div class="grid md:grid-cols-2 gap-8 items-center">
                <!-- أدوات التحكم -->
                <div class="space-y-6 bg-slate-800/50 p-6 rounded-xl border border-slate-700">
                    <div>
                        <label class="flex justify-between font-semibold mb-2">
                            <span>الجهد الكهربائي (Voltage):</span>
                            <span id="val-voltage" class="text-cyan-400 font-bold">12 V</span>
                        </label>
                        <input type="range" id="input-voltage" min="1" max="240" value="12" class="w-full accent-cyan-400 cursor-pointer" oninput="updatePhysicsUI()">
                    </div>

                    <div>
                        <label class="flex justify-between font-semibold mb-2">
                            <span>المقاومة الكهربائية (Resistance):</span>
                            <span id="val-resistance" class="text-amber-400 font-bold">10 Ω</span>
                        </label>
                        <input type="range" id="input-resistance" min="1" max="100" value="10" class="w-full accent-amber-400 cursor-pointer" oninput="updatePhysicsUI()">
                    </div>

                    <button onclick="runPhysicsExperiment()" class="w-full py-3 bg-gradient-to-r from-cyan-500 to-blue-600 hover:from-cyan-400 hover:to-blue-500 rounded-xl font-bold text-white shadow-lg transition transform active:scale-95">
                        تشغيل المحاكاة وحساب النتائج (Back-end) 🚀
                    </button>
                </div>

                <!-- شاشة العرض والنتائج -->
                <div class="bg-slate-900 p-6 rounded-xl border border-slate-700 flex flex-col items-center justify-center text-center space-y-4">
                    <!-- محاكاة بصرية للمصباح -->
                    <div id="bulb-glow" class="w-24 h-24 rounded-full bg-yellow-400/20 flex items-center justify-center border-2 border-yellow-400/50 transition-all duration-300">
                        <span class="text-5xl">💡</span>
                    </div>
                    <p id="bulb-status" class="text-sm text-slate-400">إضاءة المصباح: متوسطة</p>

                    <div class="grid grid-cols-2 gap-4 w-full pt-4 border-t border-slate-800">
                        <div class="bg-slate-800 p-3 rounded-lg">
                            <span class="text-xs text-slate-400 block">شدة التيار (I)</span>
                            <span id="res-current" class="text-2xl font-bold text-emerald-400">1.20 A</span>
                        </div>
                        <div class="bg-slate-800 p-3 rounded-lg">
                            <span class="text-xs text-slate-400 block">القدرة المستهلكة (P)</span>
                            <span id="res-power" class="text-2xl font-bold text-purple-400">14.40 W</span>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- تجربة الكيمياء: تفاعل الحمض والقاعدة -->
        <section id="tab-chemistry" class="hidden glass-card rounded-2xl p-6 md:p-8 shadow-2xl">
            <div class="border-b border-slate-700 pb-4 mb-6">
                <h2 class="text-2xl font-bold text-emerald-400">تجربة 2: مختبر الكيمياء (قياس الأس الهيدروجيني pH)</h2>
                <p class="text-slate-400 text-sm mt-1">أضف قطرات من الحمض أو القاعدة إلى المحلول وراقب تغير اللون ودرجة الـ pH.</p>
            </div>

            <div class="grid md:grid-cols-2 gap-8 items-center">
                <!-- أدوات التحكم الكيميائية -->
                <div class="space-y-4 bg-slate-800/50 p-6 rounded-xl border border-slate-700">
                    <p class="font-semibold text-slate-300 mb-2">اختر المادة المراد إضافتها للدورق:</p>
                    
                    <div class="grid grid-cols-2 gap-3">
                        <button onclick="addChemical('acid')" class="py-3 px-4 bg-rose-600/80 hover:bg-rose-600 rounded-xl font-bold text-white transition flex items-center justify-center gap-2">
                            <span>🧪</span> إضافة حمض (HCl)
                        </button>
                        <button onclick="addChemical('base')" class="py-3 px-4 bg-indigo-600/80 hover:bg-indigo-600 rounded-xl font-bold text-white transition flex items-center justify-center gap-2">
                            <span>🧼</span> إضافة قاعدة (NaOH)
                        </button>
                    </div>

                    <button onclick="addChemical('reset')" class="w-full py-2.5 bg-slate-700 hover:bg-slate-600 rounded-xl text-sm font-semibold text-slate-200 transition">
                        🔄 تفريغ الدورق وإعادة الضبط (ماء مقطر pH = 7)
                    </button>
                </div>

                <!-- الدورق الزجاجي التفاعلي -->
                <div class="bg-slate-900 p-6 rounded-xl border border-slate-700 flex flex-col items-center justify-center">
                    <!-- شكل الدورق -->
                    <div class="relative w-32 h-44 border-4 border-slate-400 border-t-0 rounded-b-3xl overflow-hidden flex items-end bg-slate-800/30 shadow-inner">
                        <div id="beaker-liquid" class="w-full h-3/5 bg-emerald-500 liquid-transition flex items-center justify-center">
                            <span class="text-xs font-bold text-white/90 drop-shadow">محلول متعادل</span>
                        </div>
                    </div>

                    <div class="mt-6 text-center space-y-1">
                        <div class="text-3xl font-bold">pH = <span id="res-ph" class="text-emerald-400">7.0</span></div>
                        <div id="res-chem-type" class="text-sm font-semibold text-slate-300">نوع المحلول: متعادل (Neutral)</div>
                    </div>
                </div>
            </div>
        </section>

        <!-- سجل التجارب (Experiment Logs) -->
        <section class="mt-8 glass-card rounded-2xl p-6">
            <h3 class="text-lg font-bold text-slate-200 mb-3 flex items-center gap-2">
                <span>📋</span> سجل العمليات الفوري (Live Server Logs)
            </h3>
            <div id="logs-container" class="bg-slate-950 rounded-xl p-4 h-36 overflow-y-auto font-mono text-xs text-slate-400 space-y-1.5 border border-slate-800">
                <div class="text-emerald-400">✓ النظام جاهز. تم الاتصال بخادم بايثون (Flask Back-end) بنجاح.</div>
            </div>
        </section>

    </main>

    <!-- أكواد الجافاسكريبت للربط مع الباك إند (API Calls) -->
    <script>
        let currentPH = 7.0;

        function switchTab(tab) {
            document.getElementById('tab-physics').classList.add('hidden');
            document.getElementById('tab-chemistry').classList.add('hidden');
            document.getElementById('btn-physics').className = "px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-200 font-semibold transition";
            document.getElementById('btn-chemistry').className = "px-4 py-2 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-200 font-semibold transition";

            document.getElementById(`tab-${tab}`).classList.remove('hidden');
            document.getElementById(`btn-${tab}`).className = "px-4 py-2 rounded-lg bg-blue-600 text-white font-semibold transition";
        }

        function updatePhysicsUI() {
            const v = document.getElementById('input-voltage').value;
            const r = document.getElementById('input-resistance').value;
            document.getElementById('val-voltage').innerText = `${v} V`;
            document.getElementById('val-resistance').innerText = `${r} Ω`;
        }

        function addLog(message) {
            const container = document.getElementById('logs-container');
            const time = new Date().toLocaleTimeString('ar-EG');
            const entry = document.createElement('div');
            entry.innerHTML = `<span class="text-slate-500">[${time}]</span> ${message}`;
            container.prepend(entry);
        }

        // إرسال البيانات إلى بايثون لحساب تجربة الفيزياء
        async function runPhysicsExperiment() {
            const voltage = parseFloat(document.getElementById('input-voltage').value);
            const resistance = parseFloat(document.getElementById('input-resistance').value);

            try {
                const response = await fetch('/api/physics/ohms-law', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ voltage, resistance })
                });
                const data = await response.json();

                document.getElementById('res-current').innerText = `${data.current} A`;
                document.getElementById('res-power').innerText = `${data.power} W`;
                document.getElementById('bulb-status').innerText = `حالة المصباح: ${data.status}`;

                // تغيير إضاءة المصباح بصرياً بناءً على القدرة
                const bulb = document.getElementById('bulb-glow');
                const intensity = Math.min(data.power / 100, 1);
                bulb.style.boxShadow = `0 0 ${intensity * 50}px rgba(250, 204, 21, ${intensity})`;
                bulb.style.backgroundColor = `rgba(250, 204, 21, ${0.1 + intensity * 0.6})`;

                addLog(`⚡ [فيزياء] الجهد=${voltage}V، المقاومة=${resistance}Ω ➔ التيار=${data.current}A، القدرة=${data.power}W`);
            } catch (error) {
                addLog(`❌ خطأ في الاتصال بالخادم: ${error}`);
            }
        }

        // إرسال البيانات إلى بايثون لحساب تجربة الكيمياء
        async function addChemical(action) {
            try {
                const response = await fetch('/api/chemistry/titration', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ current_ph: currentPH, action: action })
                });
                const data = await response.json();
                currentPH = data.new_ph;

                document.getElementById('res-ph').innerText = currentPH.toFixed(1);
                document.getElementById('res-ph').style.color = data.color_hex;
                document.getElementById('res-chem-type').innerText = `نوع المحلول: ${data.classification}`;

                const liquid = document.getElementById('beaker-liquid');
                liquid.style.backgroundColor = data.color_hex;
                liquid.innerHTML = `<span class="text-xs font-bold text-white drop-shadow">${data.classification}</span>`;

                addLog(`🧬 [كيمياء] العملية: ${action} ➔ درجة pH الجديدة = ${currentPH.toFixed(1)} (${data.classification})`);
            } catch (error) {
                addLog(`❌ خطأ في الاتصال بالخادم: ${error}`);
            }
        }
    </script>
</body>
</html>
"""

# ==========================================
# 2. الخلفية البرمجية (Back-end APIs - Python)
# ==========================================

@app.route('/')
def index():
    """عرض الصفحة الرئيسية للمختبر الافتراضي"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/physics/ohms-law', methods=['POST'])
def calculate_ohms_law():
    """معادلات الفيزياء: حساب قانون أوم والقدرة الكهربائية"""
    data = request.get_json()
    voltage = float(data.get('voltage', 0))
    resistance = float(data.get('resistance', 1))

    if resistance <= 0:
        return jsonify({'error': 'المقاومة يجب أن تكون أكبر من صفر'}), 400

    # حساب شدة التيار I = V / R والقدرة P = V * I
    current = round(voltage / resistance, 2)
    power = round(voltage * current, 2)

    # تحديد حالة المصباح بناءً على القدرة
    if power < 10:
        status = "إضاءة خافتة جداً"
    elif power < 60:
        status = "إضاءة طبيعية ومستقرة"
    elif power < 150:
        status = "إضاءة ساطعة قوية"
    else:
        status = "تحذير: حمل زائد! قد يحترق المصباح ⚠️"

    return jsonify({
        'current': current,
        'power': power,
        'status': status
    })

@app.route('/api/chemistry/titration', methods=['POST'])
def calculate_ph():
    """معادلات الكيمياء: محاكاة تغير الأس الهيدروجيني (pH) ولون المحلول"""
    data = request.get_json()
    current_ph = float(data.get('current_ph', 7.0))
    action = data.get('action', 'reset')

    if action == 'acid':
        new_ph = max(1.0, round(current_ph - 0.8, 1))
    elif action == 'base':
        new_ph = min(14.0, round(current_ph + 0.8, 1))
    else:
        new_ph = 7.0

    # تصنيف المحلول وتحديد لونه حسب مقياس pH
    if new_ph < 6.5:
        classification = "حمضي (Acidic)"
        color_hex = "#f43f5e"  # أحمر وردي
    elif new_ph > 7.5:
        classification = "قاعدي (Alkaline)"
        color_hex = "#6366f1"  # أزرق نيلي
    else:
        classification = "متعادل (Neutral)"
        color_hex = "#10b981"  # أخضر زمردي

    return jsonify({
        'new_ph': new_ph,
        'classification': classification,
        'color_hex': color_hex
    })

if __name__ == '__main__':
    print("🚀 جاري تشغيل خادم المختبر الافتراضي على الرابط: http://127.0.0.1:5000")
    app.run(debug=True, port=5000)