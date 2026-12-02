import uuid
from main.domain.common.utils.settings import Settings
from django.conf import settings
from django.shortcuts import render, redirect
from django.contrib.auth import login,logout, authenticate
from django.contrib.auth.models import Group
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.i18n import set_language as django_set_language
from main.architecture.persistence.models.User import User
from main.domain.common.enum.GroupEnum import GroupEnum
from main.interface.ui.forms.general.CreateUserForm import CreateUserForm
from main.interface.ui.forms.general.UserResetPasswordForm import UserResetPasswordForm
from main.architecture.messaging.email.UserMail import UserMail
from main.domain.general.service.FailedLoginAttemptService import FailedLoginAttemptService
from django.core.exceptions import ValidationError
from main.domain.common.service.ConfirmationUserService import ConfirmationUserService
from main.domain.common.utils.url import get_full_url
from main.domain.common.decorator.detectNotConfirmedAccount import detect_not_confirmed_account
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from main.domain.common.utils.ServerNotificationBuilder import ServerNotificationBuilder
from main.architecture.persistence.repository.UserNotificationDismissalRepository import UserNotificationDismissalRepository
from main.architecture.persistence.repository.GeneralNotificationRepository import GeneralNotificationRepository
from main.architecture.persistence.repository.UserTiersRepository import UserTiersRepository
from main.architecture.persistence.repository.UserRepository import UserRepository
from main.architecture.persistence.repository.HomeDemoItemRepository import HomeDemoItemRepository
from main.architecture.persistence.repository.PlaylistRepository import PlaylistRepository

from django_ratelimit.decorators import ratelimit
from main.domain.general.service.ResetPasswordService import ResetPasswordService
from main.domain.general.service.OnboardingContextService import OnboardingContextService
from main.interface.ui.forms.general.UserPasswordForm import UserPasswordForm
from main.domain.common.enum.HtmlDefaultPageEnum import HtmlDefaultPageEnum
from main.domain.common.enum.ErrorMessageEnum import ErrorMessageEnum
from main.domain.common.enum.AdvertisingEnum import AdvertisingEnum
from main.domain.common.utils.logger import logger

from main.domain.common.enum.UserActivityTypeEnum import UserActivityTypeEnum
from main.domain.common.helper.ActivityContextHelper import ActivityContextHelper
from main.domain.general.helper.TimestampToken import TimestampToken
from main.interface.ui.forms.general.SupportContactForm import SupportContactForm
from main.domain.general.dto.SupportContactDto import SupportContactDto
from main.domain.general.service.SupportContactService import SupportContactService
from main.domain.general.service.FAQService import FAQService
from main.domain.general.service.ChangelogService import ChangelogService, ChangelogUnavailable


def error_404(request: HttpRequest, exception: Exception) -> HttpResponse:
    logger.error(f"error_handler_404 called triggered for request: {request.path} with exception: {exception}")
    return render(request, HtmlDefaultPageEnum.ERROR_404.value, status=404)


@detect_not_confirmed_account()
@require_http_methods(['GET'])
def home(request: HttpRequest) -> HttpResponse:
    """
    Vue de la page d'accueil.
    
    Affiche la page d'accueil principale de l'application.
    Redirige les utilisateurs non confirmés selon le décorateur.
    
    Args:
        request (HttpRequest): Requête HTTP
        
    Returns:
        HttpResponse: Page d'accueil rendue
    """
    home_demo_items = HomeDemoItemRepository().get_active_random_items(limit=4)
    return render(request, "Html/General/home.html", {
        "title": "Accueil",
        "link_donation": Settings.get("LINK_DONATION"),
        "home_demo_items": home_demo_items,
        "home_community_stats": PlaylistRepository().get_community_copiable_stats(),
    })


@require_http_methods(['GET'])
def faq(request: HttpRequest) -> HttpResponse:
    return render(request, "Html/General/faq.html", {
        "title": "FAQ",
        "faq_groups": FAQService().get_faqs(request.LANGUAGE_CODE),
    })


@require_http_methods(['GET'])
def changelog(request: HttpRequest) -> HttpResponse:
    try:
        changelog_html = ChangelogService().get_html()
    except ChangelogUnavailable:
        logger.exception("Unable to load the public changelog")
        return render(request, "Html/General/changelog.html", {"unavailable": True}, status=503)
    return render(request, "Html/General/changelog.html", {"changelog_html": changelog_html})


@require_http_methods(['GET'])
def legal_notice(request: HttpRequest) -> HttpResponse:
    """
    Vue de la page des mentions légales.
    
    Args:
        request (HttpRequest): Requête HTTP
        
    Returns:
        HttpResponse: Page des mentions légales rendue
    """
    return render(request, 
                  "Html/General/legal_notice.html",
                  {"title": "Mention légal", 
                   "email_contact": Settings.get('EMAIL_CONTACT'), 
                   "legal_raison_sociale": Settings.get('LEGAL_RAISON_SOCIALE'), 
                   "legal_hebergeur_name": Settings.get('LEGAL_HEBERGEUR_NAME'), 
                   "legal_hebergeur_adress": Settings.get('LEGAL_HEBERGEUR_ADRESS'), 
                   "legal_hebergeur_contact": Settings.get('LEGAL_HEBERGEUR_CONTACT')})


@require_http_methods(['GET', 'POST'])
@ratelimit(key='ip', rate='5/10m', method='POST', block=True)
def support_contact(request: HttpRequest) -> HttpResponse:
    """
    Page publique de contact support.

    Permet d'envoyer un message à support@ambianceboard.com.
    """
    initial_data = {}
    if request.user.is_authenticated:
        initial_data = {
            'name': request.user.username,
            'email': request.user.email,
        }

    if request.method == 'POST':
        form = SupportContactForm(request.POST)
        if form.is_valid():
            if form.cleaned_data['website']:
                return redirect('supportContact')

            if not TimestampToken.is_support_form_token_valid(
                request.POST.get('support_form_token')
            ):
                form.add_error(None, _("views.support_contact.error_too_fast"))
            else:
                cleaned = form.cleaned_data
                payload = SupportContactDto(
                    email=cleaned['email'],
                    subject=cleaned['subject'],
                    message=cleaned['message'],
                )

                try:
                    SupportContactService().send(payload)
                    ServerNotificationBuilder(request).set_message(
                        "Votre message a bien ete envoye au support."
                    ).set_statut("success").send()
                    return redirect('supportContact')
                except Exception as e:
                    logger.error(f"support contact error : {e}")
                    ServerNotificationBuilder(request).set_message(
                        "Impossible d'envoyer votre message pour le moment. Merci de reessayer plus tard."
                    ).set_statut("error").send()
    else:
        form = SupportContactForm(initial=initial_data)

    return render(request, 'Html/General/support_contact.html', {
        'title': 'Contacter le support',
        'form': form,
        'support_form_token': TimestampToken.create_support_form_token(),
    })

@require_http_methods(['GET', 'POST'])
@ratelimit(key='ip', rate='5/m', method='POST', block=True)
def create_account(request: HttpRequest) -> HttpResponse:
    """
    Vue de création de compte utilisateur.
    
    Gère la création d'un nouveau compte utilisateur avec :
    - Validation du formulaire
    - Attribution du groupe utilisateur standard
    - Envoi d'emails de bienvenue et de confirmation
    - Création du tier utilisateur
    - Gestion des erreurs
    
    Args:
        request (HttpRequest): Requête HTTP
        
    Returns:
        HttpResponse: Page de création de compte ou redirection vers login
    """
    errors = []
    if request.method == 'POST':
        form = CreateUserForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                group = Group.objects.get(name=GroupEnum.USER_STANDARD.name)
                group.user_set.add(user)
                UserMail(user).send_welcome_email()
                try:
                    confirmation_user_service = ConfirmationUserService(user)
                    url = get_full_url(confirmation_user_service.generation_uri())
                    UserMail(user).send_account_confirmation_email(url)
                    ServerNotificationBuilder(request).set_message(
                        "Un email de confirmation a été envoyé à votre adresse."
                    ).set_statut("info").send()
                except Exception as e:
                    logger.error(e)
                logger.info(f"User {user.username} created")
                UserTiersRepository().create(user)
                ActivityContextHelper.set_action(request, activity_type=UserActivityTypeEnum.REGISTRATION, user=user)
                
                # conexion automatique après création de compte
                raw_password = form.cleaned_data["password"]
                auth_user = authenticate(request, username=user.username, password=raw_password)
                if auth_user is not None:
                    login(request, auth_user)
                    return redirect("home")
                return redirect('login')
            except Exception as e:
                logger.error(e)
    else:
        form = CreateUserForm()
    return render(request, 'Html/Account/create_account.html', {'form': form, 'errors':errors})

@require_http_methods(['GET'])
def login_view(request: HttpRequest) -> HttpResponse:
    context = {}
    return render(request, 'Html/Account/login.html', context)

@require_http_methods(['POST'])
@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def login_post(request: HttpRequest): 
    if request.method == 'POST':
        identifiant = request.POST['identifiant']
        password = request.POST['password']
        failed_login_attempt_service = FailedLoginAttemptService(request, identifiant)
        
        user = authenticate(request, username=identifiant, password=password)
            
        if user is not None:
            login(request, user)
            failed_login_attempt_service.purge()
            ActivityContextHelper.set_action(request, activity_type=UserActivityTypeEnum.LOGIN, user=user)
            response = redirect('home')
            if user.language:
                translation.activate(user.language)
                response.set_cookie(
                    settings.LANGUAGE_COOKIE_NAME,
                    user.language,
                    max_age=settings.LANGUAGE_COOKIE_AGE,
                    path=settings.LANGUAGE_COOKIE_PATH,
                    domain=settings.LANGUAGE_COOKIE_DOMAIN,
                    secure=settings.LANGUAGE_COOKIE_SECURE,
                    httponly=settings.LANGUAGE_COOKIE_HTTPONLY,
                    samesite=settings.LANGUAGE_COOKIE_SAMESITE,
                )
            return response
        
        # wrong password
        failed_login_attempt_service.add_or_create_failed_login_attempt()
        if(failed_login_attempt_service.is_timeout()) :
            return render(request, HtmlDefaultPageEnum.ERROR_429.value, status=429)
    return redirect('login')


@require_http_methods(['POST'])
def set_language(request: HttpRequest) -> HttpResponse:
    """
    Change la langue courante et la persiste sur l'utilisateur connecté.
    """
    response = django_set_language(request)
    language = request.POST.get('language')
    if request.user.is_authenticated and language in dict(settings.LANGUAGES) and request.user.language != language:
        request.user.language = language
        request.user.save(update_fields=['language'])
    return response


@require_http_methods(['GET'])
def logout_view(request: HttpRequest) -> HttpResponse:
    """
    Vue de déconnexion utilisateur.
    
    Déconnecte l'utilisateur s'il est authentifié et redirige vers l'accueil.
    
    Args:
        request (HttpRequest): Requête HTTP
        
    Returns:
        HttpResponse: Redirection vers la page d'accueil
    """
    if request.user.is_authenticated:
        ActivityContextHelper.set_action(request, activity_type=UserActivityTypeEnum.LOGOUT, user=request.user)
        logout(request)
    return redirect('home')

@login_required
@require_http_methods(['POST'])
@ratelimit(key='ip', rate='3/m', method='POST', block=True)
def resend_email_confirmation(request) -> JsonResponse:
    if request.user.is_authenticated and request.method == 'POST' and request.user.isConfirmed == False :
        try:
            confirmation_user_service = ConfirmationUserService(request.user)
            url = get_full_url(confirmation_user_service.generation_uri())
            UserMail(request.user).send_account_confirmation_email(url)
            return JsonResponse({"message": "email send"}, status=200)
        except Exception as e:
            logger.error(f"resend confirmation error : {e}")
            return JsonResponse({"error": "Cannot send email"}, status=500)
    return JsonResponse({"error": ErrorMessageEnum.NOT_ACCEPTABLE.trad()}, status=406)

@login_required
@require_http_methods(['POST'])
@ratelimit(key='ip', rate='3/m', method='POST', block=True)
def dismiss_general_notification(request, notification_uuid: uuid.UUID) -> JsonResponse:
    if request.method == 'POST':
        try:
            general_information = GeneralNotificationRepository().get_notification_by_uuid(uuid=notification_uuid)
            if not general_information:
                raise ValidationError("Notification not found")
            UserNotificationDismissalRepository().dismiss_notification(request.user, general_information.id)
            return JsonResponse({"message": "Notification dismissed"}, status=200)
        except Exception as e:
            logger.error(f"dismiss notification error : {e}")
            return JsonResponse({"error": "Cannot dismiss notification"}, status=500)
    return JsonResponse({"error": ErrorMessageEnum.NOT_ACCEPTABLE.trad()}, status=406)
            

@require_http_methods(['GET', 'POST'])
@ratelimit(key='ip', rate='3/m', method='POST', block=True)
def send_reset_password(request):
    if request.method == 'POST':
        form = UserResetPasswordForm(request.POST)
        try:
            if form.is_valid():
                user = form.cleaned_data["identifier"]  # Contient l'instance User
                logger.info("reset password for user : " + str(user))
                url = get_full_url(ResetPasswordService(user).generation_uri())
                UserMail(user).send_reset_password_email(url)
        except Exception as e:
            logger.error(f"reset password error : {e}")
        ServerNotificationBuilder(request).set_message("Email envoyé si l'addresse existe").set_statut("info").send()
    else : 
        form = UserResetPasswordForm()
    return render(request, 'Html/Account/send_reset_password.html', {'form':form})

@require_http_methods(['GET', 'POST'])
@ratelimit(key='ip', rate='3/m', method='POST', block=True)
def token_validation_reset_password(request, uuid_user:str, token_reinitialisation:str):
    user = UserRepository().get_user(uuid_user)
    if user is None :
        return render(request, HtmlDefaultPageEnum.ERROR_404.value, status=404)
    
    is_valid = False
    reset_password_service = ResetPasswordService(user)
    try: 
        reset_password_service.verification_token(token_reinitialisation)
        is_valid = True
    except Exception as e:
        logger.error(f"token validation error : {e}")
        
    if not is_valid:
        return render(request, HtmlDefaultPageEnum.ERROR_404.value, status=404)
    
    
    if request.method == 'POST':
        form = UserPasswordForm(request.POST,instance=user)
        if form.is_valid():
            try:
                user = form.save()
                logger.info(f"User password modified{user.username}")
                ServerNotificationBuilder(request).set_message("Mot de passe modifié").set_statut("info").send()
                UserMail(user).send_password_changed_email()
                reset_password_service.clean()
                return redirect('login')
            except Exception as e:
                logger.error(e)
    if request.method == 'GET':
        form = UserPasswordForm(instance=user)
    return render(request, 'Html/Account/reset_password.html', {'form':form})


@require_http_methods(['GET'])
def pricing(request: HttpRequest) -> HttpResponse:
    """
    Vue de la page de tarification.
    
    Affiche les différents tiers d'utilisateurs avec leurs tarifs et fonctionnalités.
    
    Args:
        request (HttpRequest): Requête HTTP
        
    Returns:
        HttpResponse: Page de tarification rendue
    """
    return render(request, "Html/General/general_pricing.html", {
        "title": "Tarification", 
        "user_tiers": Settings.get('USER_TIERS')
    })

@require_http_methods(['POST'])
def dismiss_trace_user_activity(request, trace_user_activity_uuid: uuid.UUID, type_activity: str) -> JsonResponse:
    if request.method == 'POST':
        try:
            activity = ActivityContextHelper.find_activity(trace_user_activity_uuid, type_activity)
            if activity:
                activity.set_end_time()
                return JsonResponse({"message": "Trace user activity dismissed"}, status=200)
            return JsonResponse({"error": ErrorMessageEnum.ELEMENT_NOT_FOUND.trad()}, status=404)
        except Exception as e:
            logger.error(f"dismiss trace user activity error : {e}")
            return JsonResponse({"error": "Cannot dismiss trace user activity"}, status=500)
    return JsonResponse({"error": ErrorMessageEnum.NOT_ACCEPTABLE.trad()}, status=406)


@require_http_methods(['GET'])
def callback_oauth_google(request) -> HttpResponse:
    """
    Vue de callback après authentification OAuth Google.
    
    Redirige vers la page d'accueil après une authentification réussie via Google.
    
    Args:
        request (HttpRequest): Requête HTTP
        
    Returns:
        HttpResponse: Redirection vers la page d'accueil
    """
    return redirect('home')


@require_http_methods(['GET'])
def onboarding_context(request: HttpRequest) -> JsonResponse:
    payload = OnboardingContextService(request).build_payload()
    return JsonResponse(payload, status=200)

@require_http_methods(['GET'])
def healthcheck(request: HttpRequest) -> JsonResponse:
    """
    Vue pour vérifier l'état de santé de l'application.
    
    Args:
        request (HttpRequest): Requête HTTP
        
    Returns:
        JsonResponse: Statut de santé de l'application
    """
    return JsonResponse({"status": "healthy"}, status=200)