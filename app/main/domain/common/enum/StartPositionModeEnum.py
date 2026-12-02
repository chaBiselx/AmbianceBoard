from django.utils.translation import gettext_lazy as _

from .BaseEnum import BaseEnum


class StartPositionModeEnum(BaseEnum):
    DISABLED = 'Disabled'
    PERCENT = 'Percentage'
    TIME = 'Time (seconds)'

    @classmethod
    def convert_to_choices(cls):
        return [(choice.name, _(choice.value)) for choice in cls]
