
class ContextPhase:
    def run(self, *args, **kwargs):
        print("Running context phase")
        return {"status": "success", "phase": "context"}
