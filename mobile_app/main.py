from kivy.lang import Builder
from kivymd.app import MDApp
from kivy.uix.screenmanager import ScreenManager, Screen
from kivymd.uix.button import MDRectangleFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.network.urlrequest import UrlRequest
import json

KV = '''
ScreenManager:
    LoginScreen:
        name: 'login'
    HomeScreen:
        name: 'home'

<LoginScreen>:
    MDBoxLayout:
        orientation: 'vertical'
        padding: "50dp"
        spacing: "20dp"
        pos_hint: {'center_x': 0.5, 'center_y': 0.5}
        size_hint: 0.8, 0.6

        MDTextField:
            id: username
            hint_text: "Username"
            helper_text: "Enter your username"
            helper_text_mode: "on_focus"
            icon_right: "account"
            icon_right_color: app.theme_cls.primary_color
            pos_hint:{'center_x': 0.5}
            size_hint_x: None
            width: "250dp"

        MDTextField:
            id: password
            hint_text: "Password"
            helper_text: "Enter your password"
            helper_text_mode: "on_focus"
            icon_right: "key-variant"
            icon_right_color: app.theme_cls.primary_color
            password: True
            pos_hint:{'center_x': 0.5}
            size_hint_x: None
            width: "250dp"

        MDRectangleFlatButton:
            text: "Login"
            pos_hint:{'center_x': 0.5}
            on_press: app.login()

<HomeScreen>:
    MDLabel:
        text: "Welcome!"
        halign: 'center'
'''

class LoginScreen(Screen):
    pass

class HomeScreen(Screen):
    pass

class MainApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Blue"
        self.sm = Builder.load_string(KV)
        return self.sm

    def login(self):
        username = self.sm.get_screen('login').ids.username.text
        password = self.sm.get_screen('login').ids.password.text

        if not username or not password:
            print("Username and password are required")
            return

        # Backend API URL
        url = "http://127.0.0.1:5000/auth/login"

        headers = {'Content-Type': 'application/json'}
        data = json.dumps({'username': username, 'password': password})

        UrlRequest(url, req_body=data, req_headers=headers, on_success=self.on_login_success, on_failure=self.on_login_failure, on_error=self.on_login_error)

    def on_login_success(self, request, result):
        print("Login successful")
        print(result)
        self.sm.current = 'home'

    def on_login_failure(self, request, result):
        print("Login failed")
        print(result)

    def on_login_error(self, request, error):
        print("Login error")
        print(error)

if __name__ == '__main__':
    MainApp().run()
