 python test_agent.py 
C:\Users\anthi\AppData\Local\Programs\Python\Python312\Lib\site-packages\langgraph\cache\base\__init__.py:8: LangChainPendingDeprecationWarning: The default value of `allowed_objects` will change in a future version. Pass an explicit value (e.g., allowed_objects='messages' or allowed_objects='core') to suppress this warning.
  from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
🚀 Starting Day 7 Agent Test Suite...
Using Test Business ID: b8077c57-8f83-4184-8090-5c611486e4f2

--- 1. Testing Intent Classifier ---
Message: 'আজকে কত বিক্রি হয়েছে?' -> Classified: SALES (Expected: SALES)
Message: 'What is my total revenue this week?' -> Classified: SALES (Expected: SALES)
Message: 'আমাদের স্টক কেমন আছে?' -> Classified: INVENTORY (Expected: INVENTORY)
Message: 'Hello, who are you?' -> Classified: GENERAL (Expected: GENERAL)
✅ Intent Classification Passed!

--- 2. Testing Agent (Structured Mode) ---

 Agent execution stack trace:

Traceback (most recent call last):
  File "S:\Anthic kumar singh\BizPilot AI\agent\tools\sales_tools.py", line 20, in _get_currency
    .execute()
     ^^^^^^^^^
  File "C:\Users\anthi\AppData\Local\Programs\Python\Python312\Lib\site-packages\postgrest\_sync\request_builder.py", line 96, in execute
    raise APIError(dict(json_obj))
postgrest.exceptions.APIError: {'message': 'column businesses.currency does not exist', 'code': '42703', 'hint': None, 'details': None}

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "S:\Anthic kumar singh\BizPilot AI\agent\graph.py", line 46, in run_agent
    result = bizpilot_graph.invoke({
             ^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\anthi\AppData\Local\Programs\Python\Python312\Lib\site-packages\langgraph\pregel\main.py", line 3365, in invoke
    for chunk in self.stream(
                 ^^^^^^^^^^^^
  File "C:\Users\anthi\AppData\Local\Programs\Python\Python312\Lib\site-packages\langgraph\pregel\main.py", line 2759, in stream
    for _ in runner.tick(
             ^^^^^^^^^^^^
  File "C:\Users\anthi\AppData\Local\Programs\Python\Python312\Lib\site-packages\langgraph\pregel\_runner.py", line 167, in tick
    run_with_retry(
  File "C:\Users\anthi\AppData\Local\Programs\Python\Python312\Lib\site-packages\langgraph\pregel\_retry.py", line 126, in run_with_retry
    return task.proc.invoke(task.input, config)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\anthi\AppData\Local\Programs\Python\Python312\Lib\site-packages\langgraph\_internal\_runnable.py", line 656, in invoke
    input = context.run(step.invoke, input, config, **kwargs)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "C:\Users\anthi\AppData\Local\Programs\Python\Python312\Lib\site-packages\langgraph\_internal\_runnable.py", line 400, in invoke
    ret = self.func(*args, **kwargs)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "S:\Anthic kumar singh\BizPilot AI\agent\nodes\sales_node.py", line 62, in execute_tool
    result = handler(**safe_args)
             ^^^^^^^^^^^^^^^^^^^^
  File "S:\Anthic kumar singh\BizPilot AI\agent\tools\sales_tools.py", line 34, in get_orders_today
    currency = _get_currency(business_id)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "S:\Anthic kumar singh\BizPilot AI\agent\tools\sales_tools.py", line 25, in _get_currency
    logger.warning(f"Failed to fetch currency for {business_id}: {e}")
                                                                  ^
NameError: name 'e' is not defined
During task with name 'execute_tool' and id 'f84fe567-71f7-cec5-5270-11013f61c336'


Query: Today's sales total
Agent Used: error
Structured Reply: Sorry, I couldn't process that right now. Please try again.

❌ TEST FAILED: Agent execution returned an error state!
