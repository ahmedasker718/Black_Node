# BlackNode API ↔️ Agents Mapping

هذا الملف يوضح ربط كل endpoint في backend Flask بالوكيل (Agent) المناسب، لتسهيل اختبار وربط النظام عبر Postman.

| Endpoint                | الوكيل (Agent)         | الوظيفة الرئيسية                                      |
|------------------------|------------------------|------------------------------------------------------|
| `/` (GET)              | -                      | Health check: يتأكد أن السيرفر يعمل                   |
| `/execute` (POST)      | Core, Intent, Spec, Security, Performance, Planner | تنفيذ مهمة شاملة: تحليل النية، توليد spec، فحص أمان، تحليل أداء، تخطيط، تنفيذ |
| `/intent` (POST)       | Intent                 | تحليل نية المستخدم فقط                                |
| `/generate-tests` (POST)| Spec, Testing          | توليد اختبارات من spec وتقييم جودتها                  |
| `/generate-devops` (POST)| DevOps                | توليد Dockerfile, Docker Compose, CI/CD, K8s, استراتيجية نشر |
| `/agents/thinking/reason` (POST)| Thinking      | تحليل منطقي معمق بناءً على النية، spec، الخطة، والسياق |

## تعليمات اختبار Postman
- استخدم Postman لإرسال طلبات إلى كل endpoint أعلاه.
- تحقق من أن كل وكيل يعيد استجابة مناسبة.
- يمكنك توسيع الـ Collection في أي وقت لإضافة وكلاء أو endpoints جديدة.

## ملاحظات
- كل endpoint يمكن ربطه بوكلاء إضافيين حسب الحاجة.
- عند إضافة وكيل جديد، أضف endpoint جديد أو حدث endpoint قائم حسب العقد (Contract) في الخطة.
