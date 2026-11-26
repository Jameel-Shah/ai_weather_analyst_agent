from langchain.messages import HumanMessage, ToolMessage
from weather_agent import weather_agent
import traceback

# Conversation
config= {
    'configurable': {
        'thread_id':  'weather_user_1'
    }
}

# User Interaction
while True:
    user_question= input('\n Ask Your Agent (type exit to quit): ').strip()

    if user_question.lower()== 'exit':
        break

    if not user_question:
        continue

    try:
        # Remember how many messages existed so we only show new ones
        state= weather_agent.get_state(config)
        start= len(state.values.get('messages', [])) if state.values else 0

        response= weather_agent.invoke(
                {
                    'messages':[
                        HumanMessage(content= user_question)
                    ]
                },
                config=config
            )

    except KeyboardInterrupt:
        break

    except Exception as e:
        print(f'\n The assistant is temporarily unavailable ({type(e).__name__}: {e}.)')
        traceback.print_exc()
        continue

    new_message= response['messages'][start:]
    
    print('\n----- TOOL RESULTS -----\n')

    for m in new_message:
        if isinstance(m, ToolMessage):
            print(f'[{m.name}] {m.content}')


    print('\n---- GEMINI RESPONSE ----\n')

    print(response['messages'][-1].text)
