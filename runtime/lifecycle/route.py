
class RoutePhase:
    def run(self, *args, **kwargs):
        print("Running route phase")
        return {"status": "success", "phase": "route"}
