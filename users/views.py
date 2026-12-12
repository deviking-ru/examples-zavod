from django.shortcuts import redirect, render
from django.contrib.auth import logout
from django.contrib.auth import get_user_model
from django.contrib.auth import login
from django.contrib.staticfiles.storage import staticfiles_storage


# from django.contrib import messages
# from django.contrib.auth.decorators import login_required

import logging


loger = logging.getLogger('main')


def login_dj(request):
    if request.GET:
        data = request.GET.dict()
        loger.info(data)
        find_or_register(request, data)

    return redirect('/')        
    

def is_valid_dtu(data=None):
    try:
        data['id'] = data.get("id", "")
        data["username"] = data.get("username", "")
        data["first_name"] = data.get("first_name", "")
        data["last_name"] = data.get("last_name", "")
        data["auth_date"] = data.get("auth_date","")
        data["hash"] = data.get("hash", "")
    except Exception as e:
        loger.error(e)
        result = False
    else:
        result = True    
    
    return result


def find_or_register(request, data=None):
    if is_valid_dtu(data):
        User = get_user_model()
        our_user = User.objects.filter(telega_id_user=data["id"]).first()
 
        if our_user:
            # messages.success(request, "Пользователь найден!")
            loger.info("User founded ID:" + our_user.telega_id_user)
            
            if our_user.telega_username != data["username"]:
                our_user.Komment_user = our_user.Komment_user + "\nВнимание! " +  data["id"] + " Был как: " + our_user.telega_id_user + " а пришел как: " + data["username"]
                our_user.save()
                loger.warning("Внимание! " +  data["id"] + " Был как: " + our_user.username + " пришел как: " + data["username"])
        else:
            # messages.error(request, "Пользователь НЕ найден!")
            loger.info("User NOT founded ID:" + data["id"] + " Making an attempt to create new user.")
            our_user = create_new_user(data)
        
        if our_user:
            if our_user.is_member:
                login_user(request, our_user)
            else:
              loger.warning("User ID: " + our_user.telega_id_user + " not member chat ST")
                
            # messages.success(request, "Пытаемся авторизоваться!")
            # loger.info("Trying to log in.")

            
def create_new_user(data=None):
    username = data['id']
    email = data['id']+'@north-stand.ru'
    pswd = '_Im'+data['id']+'$'
    res = None
    
    if len(data) > 0 :
        User = get_user_model()
        try:
            new_user = User.objects.create_user(username, email, pswd)
            new_user.telega_username = data['username']
            new_user.first_name = data['first_name']
            new_user.last_name = data.get('last_name', '')
            new_user.telega_id_user = data['id']
            new_user.telega_photo_url = data.get('photo_url', '')
            new_user.telega_hash = data['hash']
            new_user.Komment_user = ""
            new_user.is_active = True
            new_user.is_member = False
            new_user.save()
            res = new_user
            loger.info("Created user username=" + new_user.username + " ID:" + new_user.telega_id_user)
        except Exception as e:
           loger.error(e)
    
    return res
            

def login_user(request, our_user):
    login(request, our_user, backend='django.contrib.auth.backends.ModelBackend')
    loger.info("User ID:" + our_user.telega_id_user + ' успешно залогинелся.')
     
            
def logout_user(request):
    logout(request)
    return redirect('/')


def prof(request):
    template_name = "users/profile/main.html"

    if not request.user.telega_photo_url:
        ava_img = staticfiles_storage.url('sitest/img/any_logo.png')
    else:
        ava_img = request.user.telega_photo_url
    
    context = {
        'ava': ava_img,
        'user_id': request.user.username, 
        'username': request.user.first_name,
        'first_name': request.user.first_name,
        'last_name': request.user.last_name,
        'email': request.user.email,
        'telegram': request.user.telega_username,
        'url_telegram': "https://t.me/"+request.user.telega_username,
    }
    
    return render(request, template_name, context)
            
# @login_required
# def testlogin(request):
#     template_name = "users/test_loged.html"
#     messages.success(request, "Пользователь залогинился!")
#     context={}
#     return render(request, template_name, context)    
         
    
    # if 
    # return         
    

    #         except Exception as e:
    #             messages.error(request, "Ошибка записи данных! Попробуйте позже еще раз.")
    #         else:
    #             messages.success(request, "Спасибо за анкету!")


# def test_bot():
    

