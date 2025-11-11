import logging, re

class _RedactFilter(logging.Filter):
    PATTERNS = [
        re.compile(r'(?i)([?&](?:key|api_key)=)([^&]+)'),
        re.compile(r'(?i)(Authorization:?\s*)(Bearer\s+)([A-Za-z0-9\-\._~\+\/]+=*)'),
        re.compile(r'(?i)(x-api-key:?\s*)([A-Za-z0-9\-\._~\+\/]+=*)'),
    ]
    def filter(self, record: logging.LogRecord) -> bool:
        msg = str(record.getMessage())
        for p in self.PATTERNS:
            msg = p.sub(lambda m: m.group(1) + (m.group(2) if m.lastindex>1 else "") + "***", msg)
        record.msg = msg
        record.args = ()
        return True

def install_redaction_filter():
    root = logging.getLogger()
    # avoid duplicate
    if not any(isinstance(f, _RedactFilter) for f in root.filters):
        root.addFilter(_RedactFilter())
