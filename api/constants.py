"""
constants file
"""
import enum


class FieldType(enum.Enum):
    TEXT = "text"
    NUMBER = "number"
    BOOLEAN = "boolean"
    DATE = "date"
    SELECT = "select"
    TEXTAREA = "textarea"
    EMAIL = "email"
    URL = "url"
