package com.example.pocketagent.core

/** Shared Android-side contract for the POPPY task protocol. */
enum class PoppyTaskStatus {
    PLANNED, AWAITING_CONFIRMATION, READY, RUNNING, PAUSED, COMPLETED, FAILED, CANCELLED
}

enum class PoppyAgentKind { ANDROID, DEVELOPER, RESEARCH, GENERAL }
enum class PoppyRiskLevel { LOW, SENSITIVE }

data class PoppyTaskRequest(
    val taskId: String,
    val instruction: String,
    val source: String = "text",
)

data class PoppyPlanStep(
    val stepId: String,
    val description: String,
    val tool: String,
    val risk: PoppyRiskLevel = PoppyRiskLevel.LOW,
    val requiresConfirmation: Boolean = false,
)

data class PoppyTaskPlan(
    val taskId: String,
    val agent: PoppyAgentKind,
    val steps: List<PoppyPlanStep>,
    val explanation: String,
)

/** Implemented by the future HTTPS client; no provider secrets belong in this app. */
interface PoppyTaskGateway {
    suspend fun submit(request: PoppyTaskRequest): PoppyTaskPlan
    suspend fun confirm(taskId: String)
    suspend fun cancel(taskId: String)
}
