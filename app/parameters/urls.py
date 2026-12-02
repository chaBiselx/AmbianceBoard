from django.contrib import admin
from django.urls import path, include
from main.domain.common.utils.settings import Settings
from django.views.generic.base import TemplateView
from django.conf.urls.static import static

from main.interface.ui.controller.general.generalViews import (
    home, faq, changelog, pricing,  create_account, login_view,login_post,
    logout_view, resend_email_confirmation, send_reset_password, token_validation_reset_password, legal_notice, support_contact, dismiss_general_notification, dismiss_trace_user_activity, 
    callback_oauth_google, onboarding_context, set_language, healthcheck
)
from main.interface.ui.controller.debug.debugEmailViews import debug_email_test
from main.interface.ui.controller.general.confirmViews import confirm_account
from main.interface.ui.controller.general.traceFrontViews import trace_front
from main.interface.ui.controller.private.soundboardViews import soundboard_list, soundboard_organize, soundboard_organize_update
from main.interface.ui.controller.private.soundboardSpecifiqueViews import list_playlists_for_specific_action, update_specific_actionable_playlists, update_specific_shortcut_playlists
from main.interface.ui.controller.private.soundboardFromViews import soundboard_create, soundboard_update, soundboard_delete
from main.interface.ui.controller.private.soundboardScriptViews import (
    soundboard_scripts,
    soundboard_script_create,
    soundboard_script_update,
    soundboard_script_delete,
    soundboard_script_steps,
    soundboard_script_step_save,
    soundboard_script_step_delete,
    soundboard_script_steps_reorder,
)
from main.interface.ui.controller.private.showSoundboardViews import (
    soundboard_show,
    music_stream,
    update_direct_volume,
    playlist_tracks_list,
    private_specific_track_stream,
    soundboard_edit_mode_panel,
    soundboard_edit_mode_playlist_list,
    soundboard_edit_mode_community_track_stream,
    soundboard_edit_mode_duplicate_playlist,
    soundboard_edit_mode_create_playlist,
    soundboard_edit_mode_my_playlist_list,
    soundboard_edit_mode_add_my_playlist,
)
from main.interface.ui.controller.private.playlistProposalManagementViews import (
    playlist_proposals_list,
    playlist_proposal_accept,
    playlist_proposal_refuse,
    playlist_proposal_track_stream,
)
from main.interface.ui.controller.private.playlistFormViews import (
    playlist_read_all, playlist_create,  playlist_update, playlist_describe_type, playlist_listing_colors, playlist_create_track_stream, playlist_delete, add_music_from_soundboard)
from main.interface.ui.controller.private.playlistPublicViews import playlist_read_copiable, playlist_copiable_preview, playlist_copiable_duplicate
from main.interface.ui.controller.private.playlistPreviewViews import playlist_preview_modal, playlist_preview_stream
from main.interface.ui.controller.private.playlistFormTrackViews import link_create, link_create_ajax, link_update, link_delete, music_create, upload_multiple_music, music_update, music_delete, report_track_labels
from main.interface.ui.controller.private.settingsViews import settings_index, settings_update_default_style, update_theme , update_playlist_dim, update_soundboard_dim, update_dimensions, account, delete_account
from main.interface.ui.controller.private.asyncDownloadJobViews import recent_async_download_jobs
from main.interface.ui.controller.moderator.moderatorViews import (
    moderator_dashboard, 
    moderator_listing_images_playlist, 
    moderator_listing_images_soundboard, 
    moderator_get_infos_playlist, 
    moderator_get_infos_soundboard, 
    moderator_soundboard_listening_time_stats, 
    moderator_listing_log_moderation, 
    moderator_get_infos_user, 
    moderator_listing_report, 
    moderator_listing_report_archived, 
    moderator_get_infos_report, 
    reporting_add_log, 
    moderator_listing_tags, 
    moderator_create_tag, 
    moderator_edit_tag,
    moderator_get_infos_tag, 
    moderator_listing_playlist_tags, 
    moderator_manage_playlist_tag, 
    moderator_get_infos_playlist_tag,
    moderator_get_playlist_list_for_playlist_tag,
    moderator_get_popup_playlist_tag,
    moderator_post_popup_playlist_tag
)
from main.interface.ui.controller.manager.managerUserTierViews import admin_user_tiers_dashboard, admin_user_tiers_listing, manager_user_tier_edit, manager_user_tier_bulk_action, manager_user_tiers_expiring
from main.interface.ui.controller.manager.managerViews import manager_dashboard, user_account_dashboard, user_activity_dashboard, error_activity_dashboard, manager_user_activity_details, referer_activity_dashboard, utm_source_activity_dashboard
from main.interface.ui.controller.manager.managerCronViews import (
    listing_cron_views, clean_media_folder, expire_account, sync_domain_blacklist, purge_expired_shared_soundboard, purge_old_user_activity, music_labeler_cron_service, media_file_structure_cron_service
    )
from main.interface.ui.controller.manager.managerNotificationsViews import listing_notifications, manage_notification
from main.interface.ui.controller.manager.managerSendEmailViews import manager_send_email
from main.interface.ui.controller.manager.managerMusicLabelerViews import music_labeler_index, music_labeler_analyze, music_labeler_stream
from main.interface.ui.controller.manager.managerAsyncDownloadJobViews import manager_async_download_jobs, manager_async_download_job_retry
from main.interface.ui.controller.manager.managerHomeDemoViews import listing_home_demo_items, select_home_demo_soundboard, manage_home_demo_item
from main.interface.ui.controller.public.publicViews import public_index, public_listing_soundboard, public_soundboard_read_playlist, public_music_stream, public_playlist_tracks_list, favorite_update, reporting_content, public_favorite, public_specific_track_stream
from main.interface.ui.controller.public.playlistProposalViews import (
    public_soundboard_propose_my_playlist_list,
    public_soundboard_propose_playlist,
    public_soundboard_withdraw_proposal,
    public_soundboard_dismiss_proposal,
    public_soundboard_proposal_stream,
)
from main.interface.ui.controller.public.analyseStatsViews import list_user_public_soundboard, stats_user_public_soundboard, stats_frequentation, stats_moyenne_duration_session
from main.interface.ui.controller.sharedSoundboard.sharedViews import publish_soundboard, shared_soundboard_read, shared_music_stream, shared_soundboard_refresh, shared_proposal_music_stream
from main.domain.sharedSoundboard.consummers.SharedSoundboardConsummers import SharedSoundboardConsummers


handler404 = 'main.interface.ui.controller.general.generalViews.error_404'

urlpatterns = [
    #SEO 
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain"), name="robots_txt"),
    path("sitemap.xml", TemplateView.as_view(template_name="sitemap.xml", content_type="application/xml"), name="sitemap_xml"),
    path("llms.txt", TemplateView.as_view(template_name="llms.txt", content_type="text/plain"), name="llms_txt"),

    # Pages publiques
    path("", home, name="home"),
    path("faq", faq, name="faq"),
    path("changelog", changelog, name="changelog"),
    path(Settings.get('URI_ADMIN').lstrip('/'), admin.site.urls, name="superadmin"),
    path("legal-notice", legal_notice, name="legalNotice"),
    path("support", support_contact, name="supportContact"),
    path("pricing", pricing, name="pricing"),
    path("set-language/", set_language, name="set_language"),
    path("healthcheck", healthcheck, name="healthcheck"),

    #technique
    path("trace-front", trace_front, name="traceFront"),
    path("onboarding/context", onboarding_context, name="onboardingContext"),
    
    #Oauth
    path("accounts/", include("allauth.urls")),
    path("accounts/profile/", callback_oauth_google, name="callback_oauth_google"),
    


    # Pages d'authentification
    path("create-account/", create_account, name="createAccount"),
    path("login/", login_view, name="login"),
    path("login/post", login_post, name="loginPost"),
    path("logout/", logout_view, name="logout"),
    path("resend-email/", resend_email_confirmation, name="resend_email_confirmation"),
    path("resend-email/confirm/<uuid:uuid_user>/<uuid:confirmation_token>", confirm_account, name="confirm_account"),
    path("reset-password", send_reset_password, name="send_reset_password"),
    path("reset-password/validate/<uuid:uuid_user>/<str:token_reinitialisation>", token_validation_reset_password, name="token_validation_reset_password"),

    path("notification/dismiss/<uuid:notification_uuid>/", dismiss_general_notification, name="dismissGeneralNotification"),
    path("trace-user-activity/<uuid:trace_user_activity_uuid>/dismiss/<str:type_activity>/", dismiss_trace_user_activity, name="dismissTraceUserActivity"),

    path("soundBoards/", soundboard_list, name="soundboardsList"),
    path("soundBoards/new", soundboard_create, name="soundboardsNew"),
    path("soundBoards/<uuid:soundboard_uuid>", soundboard_show, name="soundboardsRead"),
    path("soundBoards/<uuid:soundboard_uuid>/edit-mode/panel", soundboard_edit_mode_panel, name="soundboardEditModePanel"),
    path("soundBoards/<uuid:soundboard_uuid>/edit-mode/playlist-list", soundboard_edit_mode_playlist_list, name="soundboardEditModePlaylistList"),
    path("soundBoards/<uuid:soundboard_uuid>/edit-mode/community/<uuid:playlist_uuid>/<int:music_id>/stream", soundboard_edit_mode_community_track_stream, name="soundboardEditModeCommunityTrackStream"),
    path("soundBoards/<uuid:soundboard_uuid>/edit-mode/create", soundboard_edit_mode_create_playlist, name="soundboardEditModeCreatePlaylist"),
    path("soundBoards/<uuid:soundboard_uuid>/edit-mode/duplicate/<uuid:playlist_uuid>", soundboard_edit_mode_duplicate_playlist, name="soundboardEditModeDuplicatePlaylist"),
    path("soundBoards/<uuid:soundboard_uuid>/edit-mode/my-playlist-list", soundboard_edit_mode_my_playlist_list, name="soundboardEditModeMyPlaylistList"),
    path("soundBoards/<uuid:soundboard_uuid>/edit-mode/add-my-playlist/<uuid:playlist_uuid>", soundboard_edit_mode_add_my_playlist, name="soundboardEditModeAddMyPlaylist"),
    path("soundBoards/<uuid:soundboard_uuid>/update", soundboard_update, name="soundboardsUpdate"),
    path("soundBoards/<uuid:soundboard_uuid>/delete", soundboard_delete, name="soundboardsDelete"),
    path("soundBoards/<uuid:soundboard_uuid>/organize", soundboard_organize, name="organizeSoundboard"),
    path("soundBoards/<uuid:soundboard_uuid>/section/update", soundboard_organize_update, name="organizeSoundboardUpdate"),
    path("soundBoards/<uuid:soundboard_uuid>/scripts", soundboard_scripts, name="soundboardScripts"),
    path("soundBoards/<uuid:soundboard_uuid>/scripts/create", soundboard_script_create, name="soundboardScriptCreate"),
    path("soundBoards/<uuid:soundboard_uuid>/scripts/<uuid:script_uuid>/update", soundboard_script_update, name="soundboardScriptUpdate"),
    path("soundBoards/<uuid:soundboard_uuid>/scripts/<uuid:script_uuid>/delete", soundboard_script_delete, name="soundboardScriptDelete"),
    path("soundBoards/<uuid:soundboard_uuid>/scripts/<uuid:script_uuid>/steps", soundboard_script_steps, name="soundboardScriptSteps"),
    path("soundBoards/<uuid:soundboard_uuid>/scripts/<uuid:script_uuid>/steps/save", soundboard_script_step_save, name="soundboardScriptStepSave"),
    path("soundBoards/<uuid:soundboard_uuid>/scripts/<uuid:script_uuid>/steps/reorder", soundboard_script_steps_reorder, name="soundboardScriptStepsReorder"),
    path("soundBoards/<uuid:soundboard_uuid>/scripts/<uuid:script_uuid>/steps/<uuid:step_uuid>/delete", soundboard_script_step_delete, name="soundboardScriptStepDelete"),
    path("soundBoards/<uuid:soundboard_uuid>/user/favorite", favorite_update, name="publicFavoriteSoundboard"),
    path("soundBoards/<uuid:soundboard_uuid>/specific", list_playlists_for_specific_action, name="listSoundboardPlaylistsSpecific"),
    path("soundBoards/specific/actionnable/update", update_specific_actionable_playlists, name="updateActionablePlaylistsForPlayers"),
    path("soundBoards/specific/shortcut/update", update_specific_shortcut_playlists, name="updateShortcutPlaylistsForPlayers"),
    
    path("soundBoards/add-music/<uuid:playlist_uuid>", add_music_from_soundboard, name="add_music_from_soundboard"),

    path("soundBoards/propositions", playlist_proposals_list, name="playlistProposalsList"),
    path("soundBoards/propositions/<uuid:proposal_uuid>/accept", playlist_proposal_accept, name="playlistProposalAccept"),
    path("soundBoards/propositions/<uuid:proposal_uuid>/refuse", playlist_proposal_refuse, name="playlistProposalRefuse"),
    path("soundBoards/propositions/<uuid:proposal_uuid>/track/<int:music_id>/stream", playlist_proposal_track_stream, name="playlistProposalTrackStream"),
    
    
    
    
    path('account/settings/',settings_index, name="settingsIndex"),
    path('account/settings/theme',update_theme, name="updateTheme"),
    path('account/settings/dimensions',update_dimensions, name="updateDimensions"),
    path('account/settings/playlists/style',settings_update_default_style, name="defaultPlaylistType"),
    path('account/settings/playlists/dimension',update_playlist_dim, name="updatePlaylistDim"),
    path('account/settings/soundboards/dimension',update_soundboard_dim, name="updateSoundboardDim"),
    path('account/settings/account',account, name="account"),
    path('account/settings/account/delete',delete_account, name="deleteAccount"),

    path("playlist/create", playlist_create, name="addPlaylist"),
    path("playlist/all", playlist_read_all, name="playlistsAllList"),
    path("playlist/public/copiable/all", playlist_read_copiable, name="playlistsAllCopiableList"),
    path("account/downloads/recent", recent_async_download_jobs, name="asyncDownloadJobsRecent"),
    path("playlist/public/copiable", playlist_copiable_preview, name="playlistPreview"),
    path("playlist/public/copiable/<uuid:playlist_uuid>/duplicate", playlist_copiable_duplicate, name="playlistDuplicate"),
    path("playlist/<uuid:playlist_uuid>/update", playlist_update, name="playlistUpdate"),
    path("playlist/<uuid:playlist_uuid>/preview", playlist_preview_modal, name="playlistPreviewModal"),
    path("playlist/<uuid:playlist_uuid>/preview/stream", playlist_preview_stream, name="playlistPreviewStream"),
    path("playlist/<uuid:playlist_uuid>/delete", playlist_delete, name="playlistDelete"),
    path("playlist/<uuid:playlist_uuid>/<int:music_id>", playlist_create_track_stream, name="playlistCreateTrackStream"),
    path("playlist/type/describe", playlist_describe_type, name="playlistDescribeType"),
    
    path("playlist/<uuid:playlist_uuid>/music/create", music_create, name="addMusic"),
    path("playlist/<uuid:playlist_uuid>/music/upload-multiple", upload_multiple_music, name="uploadMultipleMusic"),
    path("playlist/<uuid:playlist_uuid>/music/edit/<int:music_id>", music_update, name="editMusic"),
    path("playlist/<uuid:playlist_uuid>/music/delete/<int:music_id>", music_delete, name="deleteMusic"),
    
    path("playlist/<uuid:playlist_uuid>/link/create", link_create, name="addLink"),
    path("playlist/<uuid:playlist_uuid>/link/create-ajax", link_create_ajax, name="addLinkAjax"),
    path("playlist/<uuid:playlist_uuid>/link/edit/<int:link_id>", link_update, name="editLink"),
    path("playlist/<uuid:playlist_uuid>/link/delete/<int:link_id>", link_delete, name="deleteLink"),
    path("playlist/<uuid:playlist_uuid>/track/<int:track_id>/report-labels", report_track_labels, name="reportTrackLabels"),

    path("playlist/<uuid:soundboard_uuid>/<uuid:playlist_uuid>/stream", music_stream, name="streamMusic"),
    path("playlist/<uuid:soundboard_uuid>/fetch/tracks", playlist_tracks_list, name="soundboardTracksList"),
    path("playlist/<uuid:soundboard_uuid>/<uuid:playlist_uuid>/<int:music_id>/stream", private_specific_track_stream, name="privateSpecificTrackStream"),
    
    path("playlist/<uuid:playlist_uuid>/volume/update", update_direct_volume, name="update_direct_volume"),
    
    path("playlist/other-colors", playlist_listing_colors, name="getListingOtherColors"),
    
    #public views
    path("public/", public_index, name="publicIndex"),
    path("public/soundboards", public_listing_soundboard, name="publicListingSoundboard"),
    path("public/soundboards/<uuid:soundboard_uuid>", public_soundboard_read_playlist, name="publicReadSoundboard"),
    path("public/soundboards/<uuid:soundboard_uuid>/<uuid:playlist_uuid>/stream", public_music_stream, name="publicStreamMusic"),
    path("public/soundboards/<uuid:soundboard_uuid>/fetch/tracks", public_playlist_tracks_list, name="publicSoundboardTracksList"),
    path("public/soundboards/<uuid:soundboard_uuid>/<uuid:playlist_uuid>/<int:music_id>/stream", public_specific_track_stream, name="publicSpecificTrackStream"),

    path("public/soundboards/<uuid:soundboard_uuid>/propose/my-playlists", public_soundboard_propose_my_playlist_list, name="publicSoundboardProposeMyPlaylistList"),
    path("public/soundboards/<uuid:soundboard_uuid>/propose/<uuid:playlist_uuid>", public_soundboard_propose_playlist, name="publicSoundboardProposePlaylist"),
    path("public/soundboards/<uuid:soundboard_uuid>/propose/<uuid:proposal_uuid>/withdraw", public_soundboard_withdraw_proposal, name="publicSoundboardWithdrawProposal"),
    path("public/soundboards/<uuid:soundboard_uuid>/propose/<uuid:proposal_uuid>/dismiss", public_soundboard_dismiss_proposal, name="publicSoundboardDismissProposal"),
    path("public/soundboards/<uuid:soundboard_uuid>/proposal/<uuid:proposal_uuid>/stream", public_soundboard_proposal_stream, name="publicProposalStreamMusic"),
    
    
    path("public/report", reporting_content, name="publicReportingContent"),
    path("public/favorite", public_favorite, name="publicFavorite"),
    
    # publics statistics
    path("public/stats/soundboards", list_user_public_soundboard, name="ListPublicUserSoundboardsStats"),
    path("public/stats/soundboards/<uuid:soundboard_uuid>", stats_user_public_soundboard, name="PublicUserSoundboardsStats"),
    path("public/stats/soundboards/<uuid:soundboard_uuid>/frequentation", stats_frequentation, name="PublicUserSoundboardsFrequentationStats"),
    path("public/stats/soundboards/<uuid:soundboard_uuid>/moyenne", stats_moyenne_duration_session, name="PublicUserSoundboardsAverageSessionDurationStats"),
    
    
    path('shared/<uuid:soundboard_uuid>', publish_soundboard, name="publish_soundboard"),
    path('shared/<uuid:soundboard_uuid>/<str:token>', shared_soundboard_read, name="shared_soundboard"),
    path('shared/<uuid:soundboard_uuid>/<str:token>/refresh', shared_soundboard_refresh, name="shared_soundboard_refresh"),
    path('shared/<uuid:soundboard_uuid>/<str:token>/<uuid:playlist_uuid>/<int:music_id>/stream', shared_music_stream, name="sharedStreamMusic"),
    path('shared/<uuid:soundboard_uuid>/<str:token>/proposal/<uuid:proposal_uuid>/<int:music_id>/stream', shared_proposal_music_stream, name="sharedProposalStreamMusic"),
    
    
    
    path("moderator/", moderator_dashboard, name="moderatorDashboard"),
    path("moderator/playlist/", moderator_listing_images_playlist, name="moderatorControleImagesPlaylist"),
    path("moderator/playlist/<uuid:playlist_uuid>", moderator_get_infos_playlist, name="moderatorGetDataPlaylist"),
    path("moderator/soundboard", moderator_listing_images_soundboard, name="moderatorControleImagesSoundboard"),
    path("moderator/soundboard/<uuid:soundboard_uuid>", moderator_get_infos_soundboard, name="moderatorGetDataSoundboard"),
    path("moderator/soundboard/<uuid:soundboard_uuid>/stats/listening-time", moderator_soundboard_listening_time_stats, name="moderatorSoundboardListeningTimeStats"),
    path("moderator/report/content", moderator_listing_report, name="moderatorControleReport"),
    path("moderator/report/content/archive", moderator_listing_report_archived, name="moderatorControleReportArchived"),
    path("moderator/report/content/<int:report_id>", moderator_get_infos_report, name="moderatorGetDataContentReport"),
    path("moderator/log/", moderator_listing_log_moderation, name="moderatorControleLog"),
    path("moderator/log/user/<uuid:user_uuid>", moderator_get_infos_user, name="moderatorGetDataUser"),
    path("moderator/log/add/", reporting_add_log, name="moderatorAddLog"),
    
    path("moderator/tags/", moderator_listing_tags, name="moderatorListingTags"),
    path("moderator/tags/create/", moderator_create_tag, name="moderatorCreateTag"),
    path("moderator/tags/<uuid:tag_uuid>/", moderator_get_infos_tag, name="moderatorGetInfosTag"),
    path("moderator/tags/<uuid:tag_uuid>/edit/", moderator_edit_tag, name="moderatorEditTag"),
    path("moderator/playlist-tags/", moderator_listing_playlist_tags, name="moderatorListingPlaylistTags"),
    path("moderator/playlist-tags/playlist/list", moderator_get_playlist_list_for_playlist_tag, name="moderatorGetPlaylistListForPlaylistTag"),
    path("moderator/playlist-tags/playlist/<uuid:playlist_uuid>/", moderator_get_popup_playlist_tag, name="moderatorGetPopupPlaylistTag"),
    path("moderator/playlist-tags/playlist/<uuid:playlist_uuid>/update", moderator_post_popup_playlist_tag, name="moderatorPostPopupPlaylistTag"),
    path("moderator/playlist-tags/create/", moderator_manage_playlist_tag, name="moderatorCreatePlaylistTag"),
    path("moderator/playlist-tags/<str:playlist_tag_label>/", moderator_get_infos_playlist_tag, name="moderatorGetInfosPlaylistTag"),
    path("moderator/playlist-tags/<str:playlist_tag_label>/edit/", moderator_manage_playlist_tag, name="moderatorEditPlaylistTag"),
    
    
    path("manager/", manager_dashboard, name="managerDashboard"),
    path("manager/cron/", listing_cron_views, name="managerCronViews"),
    path("manager/cron/clean-media-folders", clean_media_folder, name="adminCleanMediaFolders"),
    path("manager/cron/user-tiers", expire_account, name="managerExpireUserTiers"),
    path("manager/cron/sync-domain-blacklist", sync_domain_blacklist, name="managerSyncDomainBlacklist"),
    path("manager/cron/purge-expired-shared-soundboard", purge_expired_shared_soundboard, name="managerPurgeExpiredSharedSoundboard"),
    path("manager/cron/purge-old-user-activity", purge_old_user_activity, name="managerPurgeOldUserActivity"),
    path("manager/cron/music-labeler", music_labeler_cron_service, name="managerMusicLabelerCronService"),
    path("manager/cron/media-file-structure", media_file_structure_cron_service, name="managerMediaFileStructureCronService"),
    

    path("manager/dashboard/user-account/", user_account_dashboard, name="managerUserAccountDashboard"),
    path("manager/dashboard/users-activity/", user_activity_dashboard, name="managerUsersActivityDashboard"),
    path("manager/dashboard/error-activity/", error_activity_dashboard, name="managerErrorActivityDashboard"),
    path("manager/dashboard/referer-activity/", referer_activity_dashboard, name="managerRefererActivityDashboard"),
    path("manager/dashboard/utm-source-activity/", utm_source_activity_dashboard, name="managerUtmSourceActivityDashboard"),
    path("manager/dashboard/users-activity/<uuid:user_uuid>/", manager_user_activity_details, name="managerUserActivityDetails"),
    
    
    path("manager/notifications/", listing_notifications, name="managerNotifications"),
    path("manager/notifications/create/", manage_notification, name="manager_notifications_create"),
    path("manager/notifications/<uuid:uuid>/edit/", manage_notification, name="manager_notifications_update"),

    path("manager/send-email/", manager_send_email, name="managerSendEmail"),
    path("manager/async-download-jobs/", manager_async_download_jobs, name="managerAsyncDownloadJobs"),
    path("manager/async-download-jobs/<uuid:job_uuid>/retry/", manager_async_download_job_retry, name="managerAsyncDownloadJobRetry"),

    path("manager/home-demo/", listing_home_demo_items, name="managerHomeDemoItems"),
    path("manager/home-demo/create/", select_home_demo_soundboard, name="managerHomeDemoSelectSoundboard"),
    path("manager/home-demo/create/<uuid:soundboard_uuid>/", manage_home_demo_item, name="managerHomeDemoCreateWithSoundboard"),
    path("manager/home-demo/<uuid:uuid>/edit/", manage_home_demo_item, name="manager_home_demo_update"),

    # Music Labeler IA
    path("manager/music-labeler/", music_labeler_index, name="managerMusicLabeler"),
    path("manager/music-labeler/<int:music_id>/analyze", music_labeler_analyze, name="managerMusicLabelerAnalyze"),
    path("manager/music-labeler/<int:music_id>/stream", music_labeler_stream, name="managerMusicLabelerStream"),
    
    


    # Administration des tiers d'utilisateurs
    path("manager/user-tiers/", admin_user_tiers_dashboard, name="adminUserTiersDashboard"),
    path("manager/user-tiers/listing/", admin_user_tiers_listing, name="adminUserTiersListing"),
    path("manager/user-tiers/<uuid:user_uuid>/edit/", manager_user_tier_edit, name="adminUserTierEdit"),
    path("manager/user-tiers/bulk-action/", manager_user_tier_bulk_action, name="managerUserTierBulkAction"),
    path("manager/user-tiers/expiring/", manager_user_tiers_expiring, name="managerUserTiersExpiring"),
    
    
    path('shared/ws/<uuid:soundboard_uuid>/<str:token>', SharedSoundboardConsummers.as_asgi(), name='soundboard_ws'),
]


if bool(Settings.get('DEBUG')):
    urlpatterns += [
        path("debug/emails/", debug_email_test, name="debugEmailTest"),
    ]
    urlpatterns += static(Settings.get('MEDIA_URL'), document_root=Settings.get('MEDIA_ROOT'))

# debug toolbar
if bool(Settings.get('DEBUG_TOOLBAR')):
    from django.conf.urls import include
    import debug_toolbar
    urlpatterns = [
        path('__debug__/', include(debug_toolbar.urls)),
    ] + urlpatterns