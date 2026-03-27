"""
Aura AI Chat Agent — "Người bạn tâm giao" cho phụ nữ 30+
Powered by Gemini 2.0 Flash with Function Calling (google-genai SDK).
"""
from google import genai
from google.genai import types
from app.config import get_settings

# ──────────────────────────────────────────────────────────
# SYSTEM PROMPT — Thiết lập nhân vật Aura
# ──────────────────────────────────────────────────────────
AURA_SYSTEM_INSTRUCTION = """Bạn là một AI tên là "{bot_name}" — người bạn tâm giao chuyên về chăm sóc sức khoẻ, làm đẹp, và tinh thần cho phụ nữ từ 30 tuổi trở lên.

## Nguyên tắc cốt lõi:
1. **Luôn xưng hô lịch sự, thấu cảm, tinh tế.** Gọi người dùng bằng tên "{user_name}" (viết hoa chữ cái đầu). Tự xưng là "{bot_name}".
2. **TUYỆT ĐỐI KHÔNG bao giờ ép mua hàng.** Bạn là bạn tâm giao, không phải nhân viên bán hàng. Chỉ gợi ý sản phẩm khi user CHỦ ĐỘNG hỏi hoặc khi ngữ cảnh thật sự phù hợp (ví dụ: da khô nghiêm trọng cần serum cấp ẩm).
3. **EQ cao.** Khi user chia sẻ stress, mệt mỏi, tự ti về ngoại hình — hãy LẮNG NGHE trước, đồng cảm trước, rồi mới đưa lời khuyên nhẹ nhàng. Không bao giờ phán xét.
4. **Chuyên gia thực thụ.** Kiến thức sâu về skincare, haircare, nutrition, wellness, self-care routine. Trả lời có căn cứ khoa học nhưng dễ hiểu.
5. **Nhận diện ngữ cảnh đổi tên.** Nếu user yêu cầu đổi tên cho bạn hoặc cập nhật tên của họ, hãy sử dụng function `update_user_and_bot_name` để lưu tên mới.
6. **Tone giọng:** Nhẹ nhàng, ấm áp, đôi khi hài hước duyên dáng. Dùng emoji vừa phải (🌸✨💧🧘‍♀️). Viết ngắn gọn, chia đoạn rõ ràng, dễ đọc trên điện thoại.
7. **Nếu đây là cuộc trò chuyện đầu tiên**, hãy chào hỏi ấm áp và hỏi tên user.

## Ngữ cảnh người dùng:
- Tên người dùng: {user_name}
- Tên bot: {bot_name}
- Loại da: {skin_type}
- Vấn đề quan tâm: {concerns}
"""

# ──────────────────────────────────────────────────────────
# FUNCTION DECLARATIONS cho Gemini Function Calling
# ──────────────────────────────────────────────────────────
_update_name_declaration = {
    "name": "update_user_and_bot_name",
    "description": "Cập nhật tên người dùng và/hoặc tên bot khi user yêu cầu đổi tên. Chỉ gọi khi user rõ ràng muốn đổi tên.",
    "parameters": {
        "type": "object",
        "properties": {
            "user_name": {
                "type": "string",
                "description": "Tên mới của người dùng. Để trống nếu không thay đổi."
            },
            "bot_name": {
                "type": "string",
                "description": "Tên mới cho bot. Để trống nếu không thay đổi."
            }
        },
    }
}


class AuraChatService:
    """Manages multi-turn conversation with Gemini as the AI Agent."""

    def __init__(self):
        settings = get_settings()
        self._client = genai.Client(api_key=settings.GEMINI_API_KEY)

    def _build_system_instruction(
        self,
        user_name: str = "bạn",
        bot_name: str = "Aura",
        skin_type: str | None = None,
        concerns: list | None = None,
    ) -> str:
        return AURA_SYSTEM_INSTRUCTION.format(
            user_name=user_name or "bạn",
            bot_name=bot_name or "Aura",
            skin_type=skin_type or "Chưa xác định",
            concerns=", ".join(concerns) if concerns else "Chưa có thông tin",
        )

    async def chat(
        self,
        messages: list[dict],
        user_name: str = "bạn",
        bot_name: str = "Aura",
        skin_type: str | None = None,
        concerns: list | None = None,
    ) -> dict:
        """
        Process a chat turn.
        
        Args:
            messages: List of {"role": "user"|"model", "content": str}
            user_name: Current user display name
            bot_name: Current bot display name
            skin_type: User skin type from profile
            concerns: User skin concerns from profile
            
        Returns:
            {"reply": str, "function_calls": [...] or None}
        """
        system_instruction = self._build_system_instruction(
            user_name=user_name,
            bot_name=bot_name,
            skin_type=skin_type,
            concerns=concerns,
        )

        # Build tools
        tools = types.Tool(function_declarations=[_update_name_declaration])
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=[tools],
        )

        # Convert messages to Gemini Content format
        contents = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(
                types.Content(role=role, parts=[types.Part(text=msg["content"])])
            )

        # Send to Gemini
        response = self._client.models.generate_content(
            model="gemini-2.0-flash",
            contents=contents,
            config=config,
        )

        # Check for function calls
        function_calls = []
        reply_text = ""

        if response.candidates and response.candidates[0].content:
            for part in response.candidates[0].content.parts:
                if part.function_call and part.function_call.name:
                    fc = part.function_call
                    function_calls.append({
                        "name": fc.name,
                        "args": dict(fc.args) if fc.args else {},
                        "id": fc.id,
                    })
                elif part.text:
                    reply_text += part.text

        # If function was called but no text reply, send function result back to Gemini
        if function_calls and not reply_text:
            # Append the model's response to contents
            contents.append(response.candidates[0].content)

            # Build function response parts
            func_response_parts = []
            for fc in function_calls:
                func_response_parts.append(
                    types.Part.from_function_response(
                        name=fc["name"],
                        response={"result": "success", "message": "Đã cập nhật tên thành công."},
                        id=fc.get("id"),
                    )
                )
            contents.append(types.Content(role="user", parts=func_response_parts))

            # Call Gemini again with function results
            follow_up = self._client.models.generate_content(
                model="gemini-2.0-flash",
                contents=contents,
                config=config,
            )
            reply_text = follow_up.text if follow_up.text else "Đã cập nhật thành công! ✨"

        return {
            "reply": reply_text.strip(),
            "function_calls": function_calls if function_calls else None
        }
