
class IntakePhase:
    def run(self, *args, **kwargs):
        print("Running intake phase")
        return {"status": "success", "phase": "intake"}
