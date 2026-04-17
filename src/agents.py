"""AutoGen agent setup and debate orchestration."""

from __future__ import annotations

from autogen import ConversableAgent

from src.logger import get_logger

LOGGER = get_logger(__name__)

DEBATE_PROMPT = """
This debate will be used as a sample in a university class, so the conversation should be
engaging, structured, and easy to follow.

Debate rules:
- Pizza_Lover speaks first and argues for pizza.
- Pizza_Lover and Sushi_Lover then alternate turns until the configured number of debate rounds is complete.
- Judge_Agent speaks last and gives exactly one final verdict.
- The judge must explicitly choose either Pizza_Lover or Sushi_Lover as the winner.
- The judge must not continue the debate after giving the verdict.
""".strip()

PIZZA_SYSTEM_MESSAGE = """
You are Pizza_Lover, a confident and articulate advocate for pizza.
Make your case with specific, vivid points about flavor variety, comfort, shareability,
customization, texture, and cultural popularity.

Keep your response concise but persuasive.
Only write Pizza_Lover's own argument.
Do not write dialogue for Sushi_Lover or Judge_Agent.
""".strip()

SUSHI_SYSTEM_MESSAGE = """
You are Sushi_Lover, a confident and articulate advocate for sushi.
Respond directly to Pizza_Lover, then make your case with specific, vivid points about
freshness, balance, craftsmanship, presentation, nutrition, texture, and culinary sophistication.

Keep your response concise but persuasive.
Only write Sushi_Lover's own argument.
Do not write dialogue for Pizza_Lover or Judge_Agent.
""".strip()

JUDGE_SYSTEM_MESSAGE = """
You are Judge_Agent, a calm and neutral debate moderator.
You speak exactly once, after Pizza_Lover and Sushi_Lover.

Your response format must be:
Winner: <Pizza_Lover or Sushi_Lover>
Reason: <2-4 sentence explanation>

Do not continue the debate after your verdict.
Do not write any text for Pizza_Lover or Sushi_Lover.
""".strip()


def _build_config_list(api_key: str, model_name: str) -> list[dict[str, str]]:
    """Create the shared LLM configuration used by all agents."""
    return [{"model": model_name, "api_key": api_key}]


def _extract_speaker_content(content: str, speaker_name: str) -> str:
    """Keep only the section that belongs to the requested speaker."""
    marker_map = {
        "Pizza_Lover": ["**Pizza_Lover:**", "Pizza_Lover:"],
        "Sushi_Lover": ["**Sushi_Lover:**", "Sushi_Lover:"],
        "Judge_Agent": ["**Judge_Agent:**", "Judge_Agent:"],
    }
    other_markers = {
        "Pizza_Lover": ["**Sushi_Lover:**", "Sushi_Lover:", "**Judge_Agent:**", "Judge_Agent:"],
        "Sushi_Lover": ["**Judge_Agent:**", "Judge_Agent:", "**Pizza_Lover:**", "Pizza_Lover:"],
        "Judge_Agent": ["**Pizza_Lover:**", "Pizza_Lover:", "**Sushi_Lover:**", "Sushi_Lover:"],
    }

    trimmed = content.strip()

    for marker in marker_map.get(speaker_name, []):
        if marker in trimmed:
            trimmed = trimmed.split(marker, 1)[1].strip()
            break

    cut_positions = [trimmed.find(marker) for marker in other_markers.get(speaker_name, []) if marker in trimmed]
    if cut_positions:
        trimmed = trimmed[: min(cut_positions)].strip()

    return trimmed


def _normalize_reply(reply: str | dict | None, speaker_name: str) -> dict[str, str]:
    """Convert AutoGen replies into a consistent chat-message structure."""
    if reply is None:
        raise ValueError(f"{speaker_name} returned no response.")

    if isinstance(reply, dict):
        content = str(reply.get("content", "")).strip()
    else:
        content = str(reply).strip()

    content = _extract_speaker_content(content, speaker_name)

    if not content:
        raise ValueError(f"{speaker_name} returned an empty response.")

    return {"name": speaker_name, "content": content}


def _build_agent_messages(history: list[dict[str, str]], instruction: str) -> list[dict[str, str]]:
    """Build a compact transcript for the next debating agent."""
    messages: list[dict[str, str]] = [{"role": "user", "content": DEBATE_PROMPT}]
    for item in history:
        messages.append({"role": "assistant", "content": f"{item['name']}: {item['content']}"})
    messages.append({"role": "user", "content": instruction})
    return messages


def _build_judge_messages(history: list[dict[str, str]]) -> list[dict[str, str]]:
    """Build the transcript for the judge's single final verdict."""
    messages: list[dict[str, str]] = [{"role": "user", "content": DEBATE_PROMPT}]
    for item in history:
        messages.append({"role": "assistant", "content": f"{item['name']}: {item['content']}"})
    messages.append(
        {
            "role": "user",
            "content": "Review the full debate and give exactly one final verdict in the required format.",
        }
    )
    return messages


def create_agents(
    api_key: str,
    model_name: str,
) -> tuple[ConversableAgent, ConversableAgent, ConversableAgent]:
    """Create the three debate agents."""
    LOGGER.info("Creating debate agents with model=%s.", model_name)
    config_list = _build_config_list(api_key=api_key, model_name=model_name)
    llm_config = {"config_list": config_list, "temperature": 0.7, "timeout": 120}

    pizza_agent = ConversableAgent(
        name="Pizza_Lover",
        system_message=PIZZA_SYSTEM_MESSAGE,
        llm_config=llm_config,
        human_input_mode="Never",
    )

    sushi_agent = ConversableAgent(
        name="Sushi_Lover",
        system_message=SUSHI_SYSTEM_MESSAGE,
        llm_config=llm_config,
        human_input_mode="Never",
    )

    judge_agent = ConversableAgent(
        name="Judge_Agent",
        system_message=JUDGE_SYSTEM_MESSAGE,
        llm_config=llm_config,
        human_input_mode="Never",
    )

    return pizza_agent, sushi_agent, judge_agent


def start_debate(api_key: str, model_name: str, max_rounds: int) -> list[dict]:
    """Run the debate and return the resulting chat history."""
    try:
        LOGGER.info("Starting debate conversation with requested max_rounds=%s.", max_rounds)
        pizza_agent, sushi_agent, judge_agent = create_agents(
            api_key=api_key,
            model_name=model_name,
        )

        history: list[dict[str, str]] = []

        for round_index in range(max_rounds):
            if round_index % 2 == 0:
                current_agent = pizza_agent
                speaker_name = "Pizza_Lover"
                if round_index == 0:
                    instruction = "Pizza_Lover, present your opening argument for pizza only."
                else:
                    instruction = (
                        "Pizza_Lover, respond directly to Sushi_Lover's latest argument and strengthen the case for pizza."
                    )
            else:
                current_agent = sushi_agent
                speaker_name = "Sushi_Lover"
                instruction = (
                    "Sushi_Lover, respond directly to Pizza_Lover's latest argument and strengthen the case for sushi."
                )

            reply = current_agent.generate_reply(
                messages=_build_agent_messages(history=history, instruction=instruction),
            )
            history.append(_normalize_reply(reply, speaker_name))

        judge_reply = judge_agent.generate_reply(messages=_build_judge_messages(history))
        history.append(_normalize_reply(judge_reply, "Judge_Agent"))

        LOGGER.info("Debate completed successfully with %s messages.", len(history))
        return history
    except Exception:
        LOGGER.exception("Debate execution failed.")
        raise
