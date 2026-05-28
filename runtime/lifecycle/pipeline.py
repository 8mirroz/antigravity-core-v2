
from .intake import IntakePhase
from .route import RoutePhase
from .context import ContextPhase
from .plan import PlanPhase
from .execute import ExecutePhase
from .validate import ValidatePhase
from .deliver import DeliverPhase
from .learn import LearnPhase

def run_task(user_input: str, project_type: str = None):
    IntakePhase().run(user_input)
    RoutePhase().run()
    ContextPhase().run()
    PlanPhase().run()
    ExecutePhase().run()
    ValidatePhase().run()
    DeliverPhase().run()
    LearnPhase().run()
    return {"status": "completed"}
