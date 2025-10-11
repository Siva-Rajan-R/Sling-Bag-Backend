from fastapi_testrunner import TestFastAPIRoutes,CustomInputFormat

test=TestFastAPIRoutes(
    custom_input=CustomInputFormat(
        method="get",
        path='/products',
        isfor_json=False,
        isfor_params=True,
        data={'cart_info':False}
    ),
    routes_tocheck=['/products']
)

test.start_test()