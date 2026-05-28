
class ValidatePhase:
    def run(self, *args, **kwargs):
        print("Running validate phase")
        return {"status": "success", "phase": "validate"}
