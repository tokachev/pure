# Tinder Web CSS/XPath selectors
# These will need to be updated as the Tinder UI changes.

CHAT_LIST_CONTAINER = '.messageList, [class*="MessageList"], [data-testid="message-list"]'
CHAT_LIST_ITEM = '.msgThread, [class*="ListItem"], [data-testid="message-thread"]'
CHAT_ITEM_NAME = '.msgThread__name, [class*="Name"], [data-testid="match-name"]'
CHAT_ITEM_PREVIEW = '.msgThread__preview, [class*="Preview"], [data-testid="last-message"]'
CHAT_ITEM_TIME = '.msgThread__time, [class*="Timestamp"]'
CHAT_ITEM_UNREAD = '.msgThread--unread, [class*="Unread"]'

MESSAGE_LIST_CONTAINER = '.chatMessages, [class*="ChatMessages"], [data-testid="chat-messages"]'
MESSAGE_ITEM = '.msg, [class*="MessageBubble"], [data-testid="msg"]'
MESSAGE_TEXT = '.msg__text, [class*="Text"], [data-testid="msg-text"]'
MESSAGE_SENDER_ME = '.msg--sent, [class*="Sent"], [data-testid="msg-sent"]'
MESSAGE_SENDER_THEM = '.msg--received, [class*="Received"], [data-testid="msg-received"]'
MESSAGE_TIME = '.msg__time, [class*="Timestamp"]'

REPLY_INPUT = '#chat-text-area, textarea[placeholder], [data-testid="chat-text-area"]'

PROFILE_NAME = '.profileCard__name, [class*="NameAge"] [class*="Name"]'
PROFILE_AGE = '.profileCard__age, [class*="NameAge"] [class*="Age"]'
PROFILE_BIO = '.profileCard__bio, [class*="Bio"]'
PROFILE_CITY = '.profileCard__city, [class*="City"]'

LOGIN_INDICATOR = '.profileCard, [class*="Dashboard"], [data-testid="profile"]'
