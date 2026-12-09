# API specification (prototype)

- `GET /api/v1/health` — حالة النموذج.
- `POST /api/v1/events` — تحليل حدث اصطناعي.
  Example body:
  ```json
  {"event":{"unusual_login":true,"external_indicator":true,"internal_evidence":true,"source_reliability":"high","multiple_signals":true}}
  ```
- `GET /api/v1/events` — عرض الأحداث المرسلة خلال تشغيل الخدمة.
- `GET /api/v1/alerts` — نقطة نهاية placeholder.

لا تعرضي API للإنترنت العام قبل إضافة المصادقة، TLS، تحديد المعدل، التسجيل الآمن، ومراجعة أمنية.
