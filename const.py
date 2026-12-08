from rf_protocols import ModulationType, RadioFrequencyCommand

DOMAIN = "gumax_rf"
CONF_TRANSMITTER = "transmitter"

FREQUENCY = 433_920_000
MODULATION = ModulationType.OOK

ON_CODE = 0x4F9A8D
OFF_CODE = 0x4F9A87

BRIGHTNESS_CODES = [0x4F9A8C, 0x4F9A82, 0x4F9A89, 0x4F9A88, 0x4F9A8A, 0x4F9A8B]

SHORT_US = 350
LONG_US = 1050
SYNC_US = 10_850
REPEATS = 15

class FixedCodeCommand(RadioFrequencyCommand):
    def __init__(self, code: int) -> None:
        self._code = code
        self.frequency = FREQUENCY
        self.modulation = MODULATION
        self.repeat_count = REPEATS
 
    def get_raw_timings(self) -> list[int]:
        timings: list[int] = []
        for i in range(23, -1, -1):
            if (self._code >> i) & 1:
                timings += [LONG_US, -SHORT_US]
            else:
                timings += [SHORT_US, -LONG_US]
        timings += [SHORT_US, -SYNC_US]
        return timings
