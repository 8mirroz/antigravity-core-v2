# runtime/adapters/contracts.py
"""
Адаптерные интерфейсы (протоколы) для AetherCore OS.
Определяют контракты взаимодействия с внешними инструментами без привязки к конкретным фреймворкам.
"""
from typing import Protocol, Any, Dict, List


class AgentRuntime(Protocol):
    def run_agent(self, agent_id: str, task: Dict[str, Any]) -> Dict[str, Any]:
        ...


class ModelGateway(Protocol):
    def complete(self, model_profile: str, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        ...


class ToolGateway(Protocol):
    def call_tool(self, tool_id: str, args: Dict[str, Any]) -> Dict[str, Any]:
        ...


class WorkflowRuntime(Protocol):
    def run_workflow(self, workflow_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        ...


class EvalBackend(Protocol):
    def run_eval(self, eval_id: str, artifact: Dict[str, Any]) -> Dict[str, Any]:
        ...


class TraceBackend(Protocol):
    def record_trace(self, trace: Dict[str, Any]) -> None:
        ...
        
        
class SandboxRuntime(Protocol):
    def execute_in_sandbox(self, command: str, env: Dict[str, str]) -> Dict[str, Any]:
        ...
        
        
class PipelineRuntime(Protocol):
    def run_pipeline(self, pipeline_id: str, steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        ...
