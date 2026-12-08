# Importing all models here makes SQLAlchemy create all tables.
# (Frozen file: add a line only when a NEW model file is created.)
from app.models.user import User            # noqa: F401
from app.models.rule_request import RuleRequest  # noqa: F401
from app.models.audit import AuditLog       # noqa: F401
