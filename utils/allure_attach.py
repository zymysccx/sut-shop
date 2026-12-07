import os
import allure

def attach_response(resp): #r:requests.Response
    #把每次HTTP请求/响应挂到Allure用例上
    if not os.getenv("PYTEST_CURRENT_TEST"):
        return #非pytest环境不记录
    req=resp.request   #PreparedRequest

    #请求附件 和 响应附件
    allure.attach(
        f"{req.method} {req.url}\n\n{req.body or ''}",
        name='request',
        attachment_type=allure.attachment_type.TEXT,
    )
    allure.attach(
        f"status={resp.status_code}\n\n{resp.text}",
        name='response',
        attachment_type=allure.attachment_type.TEXT,
    )