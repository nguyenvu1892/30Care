import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:image_picker/image_picker.dart';
import '../../../core/theme/app_colors.dart';
import '../bloc/chat_bloc.dart';
import '../models/chat_message.dart';
import '../widgets/chat_bubble.dart';
import '../widgets/typing_indicator.dart';
import '../widgets/message_limit_bar.dart';

class ChatScreen extends StatefulWidget {
  const ChatScreen({super.key});

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final _controller = TextEditingController();
  final _scrollController = ScrollController();
  final _picker = ImagePicker();

  @override
  void dispose() {
    _controller.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.animateTo(
          _scrollController.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  void _onSend(BuildContext context) {
    final text = _controller.text.trim();
    if (text.isEmpty) return;

    // Mọi tin nhắn đều gửi thẳng đến Gemini Agent xử lý
    context.read<ChatBloc>().add(SendMessageEvent(text));
    _controller.clear();
  }

  Future<void> _onPickImage(BuildContext context) async {
    final XFile? image = await _picker.pickImage(source: ImageSource.gallery);
    if (image != null && context.mounted) {
      context.read<ChatBloc>().add(SendImageEvent(image.path));
    }
  }

  void _showUpgradeDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        backgroundColor: AppColors.surface,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
        title: const Text('Nâng cấp Premium ✨'),
        content: const Text(
          'Trò chuyện không giới hạn với Aura, mở khóa phân tích da nâng cao, và nhiều tính năng độc quyền khác.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: Text('Để sau', style: TextStyle(color: AppColors.textMuted)),
          ),
          ElevatedButton(
            onPressed: () {
              context.read<ChatBloc>().add(UpgradePremiumEvent());
              Navigator.pop(context);
            },
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.primary,
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            ),
            child: const Text('Nâng cấp ngay', style: TextStyle(color: Colors.white)),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return BlocConsumer<ChatBloc, ChatState>(
      listener: (context, state) => _scrollToBottom(),
      builder: (context, state) {
        return Scaffold(
          backgroundColor: AppColors.background,
          appBar: AppBar(
            title: Row(
              children: [
                Container(
                  width: 32,
                  height: 32,
                  decoration: BoxDecoration(
                    color: AppColors.primaryLight.withOpacity(0.4),
                    shape: BoxShape.circle,
                  ),
                  child: const Center(
                    child: Text('🌸', style: TextStyle(fontSize: 18)),
                  ),
                ),
                const SizedBox(width: 10),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      state.botName.isEmpty ? 'Aura' : state.botName,
                      style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w600),
                    ),
                    if (state.isTyping)
                      Text(
                        'Đang soạn...',
                        style: Theme.of(context).textTheme.labelSmall?.copyWith(color: AppColors.primary),
                      ),
                  ],
                ),
              ],
            ),
            actions: [
              if (state.isOnboardingComplete && !state.isPremium)
                Padding(
                  padding: const EdgeInsets.only(right: 12),
                  child: Chip(
                    label: Text(
                      '${state.messagesRemaining}/${state.maxFreeMessages}',
                      style: TextStyle(
                        color: state.messagesRemaining <= 3 ? AppColors.primary : AppColors.textMuted,
                        fontWeight: FontWeight.w600,
                        fontSize: 12,
                      ),
                    ),
                    backgroundColor: AppColors.surface,
                    side: BorderSide(color: AppColors.accentSeed),
                  ),
                ),
            ],
          ),
          body: Column(
            children: [
              // Message list
              Expanded(
                child: Builder(
                  builder: (context) {
                    // Lọc bỏ system messages (trigger ẩn)
                    final visibleMessages = state.messages
                        .where((m) => m.type != MessageType.system)
                        .toList();
                    return ListView.builder(
                      controller: _scrollController,
                      padding: const EdgeInsets.symmetric(vertical: 16),
                      itemCount: visibleMessages.length + (state.isTyping ? 1 : 0),
                      itemBuilder: (context, index) {
                        if (index == visibleMessages.length && state.isTyping) {
                          return const TypingIndicator();
                        }
                        return ChatBubble(
                          message: visibleMessages[index],
                          botName: state.botName,
                        );
                      },
                    );
                  },
                ),
              ),

              // Freemium limit bar
              if (state.isOnboardingComplete)
                MessageLimitBar(
                  remaining: state.messagesRemaining,
                  max: state.maxFreeMessages,
                  isPremium: state.isPremium,
                  onUpgrade: () => _showUpgradeDialog(context),
                ),

              // Input bar
              _buildInputBar(context, state),
            ],
          ),
        );
      },
    );
  }

  Widget _buildInputBar(BuildContext context, ChatState state) {
    final canSend = state.canSendMessage;

    return Container(
      padding: EdgeInsets.only(
        left: 12,
        right: 12,
        top: 8,
        bottom: MediaQuery.of(context).padding.bottom + 8,
      ),
      decoration: BoxDecoration(
        color: AppColors.surface,
        boxShadow: [
          BoxShadow(
            color: AppColors.textMuted.withOpacity(0.05),
            blurRadius: 10,
            offset: const Offset(0, -4),
          ),
        ],
      ),
      child: Row(
        children: [
          // Attach image button (chỉ hiện sau Onboarding)
          if (state.isOnboardingComplete && canSend)
            IconButton(
              icon: Icon(Icons.image_outlined, color: AppColors.primary),
              onPressed: () => _onPickImage(context),
            ),

          // Text field
          Expanded(
            child: Container(
              decoration: BoxDecoration(
                color: AppColors.background,
                borderRadius: BorderRadius.circular(24),
              ),
              child: TextField(
                controller: _controller,
                enabled: canSend,
                onSubmitted: (_) => _onSend(context),
                textInputAction: TextInputAction.send,
                style: Theme.of(context).textTheme.bodyMedium,
                decoration: InputDecoration(
                  hintText: canSend
                      ? 'Nhắn tin cho ${state.botName}...'
                      : 'Nâng cấp Premium để tiếp tục...',
                  hintStyle: TextStyle(color: AppColors.textMuted.withOpacity(0.6)),
                  border: InputBorder.none,
                  contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                ),
              ),
            ),
          ),
          const SizedBox(width: 8),

          // Send / Upgrade button
          canSend
              ? GestureDetector(
                  onTap: () => _onSend(context),
                  child: Container(
                    width: 40,
                    height: 40,
                    decoration: BoxDecoration(
                      color: AppColors.primary,
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(Icons.arrow_upward_rounded, color: Colors.white, size: 22),
                  ),
                )
              : GestureDetector(
                  onTap: () => _showUpgradeDialog(context),
                  child: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                    decoration: BoxDecoration(
                      color: AppColors.primary,
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: const Text('Nâng cấp', style: TextStyle(color: Colors.white, fontWeight: FontWeight.w600, fontSize: 13)),
                  ),
                ),
        ],
      ),
    );
  }
}
