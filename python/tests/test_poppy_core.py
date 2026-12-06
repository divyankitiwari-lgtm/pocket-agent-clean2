import unittest

from poppy_core import PoppyEngine, TaskRequest, TaskStatus, AgentKind
from poppy_core.models import RiskLevel
from poppy_core.policy import can_auto_execute


class PoppyCoreTests(unittest.TestCase):
    def setUp(self):
        self.engine = PoppyEngine()

    def test_android_request_routes_to_android_agent(self):
        record = self.engine.submit(TaskRequest("Open Settings and find Wi-Fi"))
        self.assertEqual(record.plan.agent, AgentKind.ANDROID)
        self.assertEqual(record.status, TaskStatus.READY)

    def test_development_request_routes_to_developer_agent(self):
        record = self.engine.submit(TaskRequest("Build an Android APK"))
        self.assertEqual(record.plan.agent, AgentKind.DEVELOPER)

    def test_sending_message_requires_confirmation(self):
        record = self.engine.submit(TaskRequest("Send a message to Alex"))
        self.assertEqual(record.status, TaskStatus.AWAITING_CONFIRMATION)
        action = record.plan.steps[1]
        self.assertEqual(action.risk, RiskLevel.SENSITIVE)
        self.assertFalse(can_auto_execute(action, permission_granted=True))
        self.engine.confirm(record.request.task_id)
        self.assertEqual(record.status, TaskStatus.READY)

    def test_missing_permission_blocks_auto_execution(self):
        record = self.engine.submit(TaskRequest("Open Settings"))
        self.assertFalse(can_auto_execute(record.plan.steps[1], permission_granted=False))

    def test_task_lifecycle(self):
        record = self.engine.submit(TaskRequest("Research Android accessibility APIs"))
        task_id = record.request.task_id
        self.engine.mark_running(task_id)
        self.engine.pause(task_id)
        self.assertEqual(self.engine.get(task_id).status, TaskStatus.PAUSED)

    def test_empty_instruction_is_rejected(self):
        with self.assertRaises(ValueError):
            TaskRequest("   ")


if __name__ == "__main__":
    unittest.main()
