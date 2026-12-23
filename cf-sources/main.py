
import base64
import json
import os

import functions_framework
import requests


def tmpl_ms_teams_adaptive_card(title: str, subtitle: str, evt_attrs: tuple):
    # Designer: https://amdesigner.azurewebsites.net/
    # color in ('Dark', 'Light', 'Accent', 'Good', 'Warning', 'Attention')
    return {
        'type': 'message',
        'attachments': [{
            'contentType': 'application/vnd.microsoft.card.adaptive',
            'summary': f'GKE Event: {title}',
            'content': {
                '$schema': 'http://adaptivecards.io/schemas/adaptive-card.json',
                'type': 'AdaptiveCard',
                'version': '1.4',
                'msteams': {
                    'width': 'full',
                },
                'body': ({
                    'type': 'TextBlock', 'wrap': True, 'weight': 'Bolder',
                    'text': title,
                }, {
                    'type': 'TextBlock', 'wrap': True, 'isSubtle': True, 'spacing': 'None',
                    'text': subtitle,
                }, {
                    'type': 'FactSet', 'spacing': 'Small',
                    'facts': tuple({'title': k, 'value': v} for k, v in evt_attrs),
                }, {
                    'type': 'TextBlock', 'wrap': True, 'size': 'Small', 'weight': 'Lighter',
                    'text': 'This message is sent from GCP Cloud Function'
                }),
                'padding': 'None'
            }
        }]
    }


def handle_security_bulletin_event(text_mesg: str, attrs: dict):
    return tmpl_ms_teams_adaptive_card(
        'GKE: SECURITY BULLETIN',
        text_mesg,
        [(key, f'{val}') for key, val in attrs.items()])


def handle_upgrade_available_event(text_mesg: str, attrs: dict):
    return handle_simple(text_mesg, attrs)


def handle_upgrade_event(text_mesg: str, attrs: dict):
    return handle_simple(text_mesg, attrs)


def handle_simple(text_mesg: str, attrs: dict):
    cluster_name = attrs.get('cluster_name', 'unknown')
    payload = json.loads(attrs.get('payload', '{}'))
    return tmpl_ms_teams_adaptive_card(
        f'GKE: {cluster_name}',
        text_mesg,
        [(key, f'{val}') for key, val in payload.items()])


def handle_unknown(text_mesg: str, attrs: dict):
    return tmpl_ms_teams_adaptive_card(
        'GKE: UNKNOWN MESSAGE',
        text_mesg,
        [(key, f'{val}') for key, val in attrs.items()])


HANDLERS = {
    'type.googleapis.com/google.container.v1beta1.SecurityBulletinEvent': handle_security_bulletin_event,
    'type.googleapis.com/google.container.v1beta1.UpgradeAvailableEvent': handle_upgrade_available_event,
    'type.googleapis.com/google.container.v1beta1.UpgradeEvent': handle_upgrade_event,
}


@functions_framework.cloud_event
def main(cloud_event):
    """Triggered from a message on a Cloud Pub/Sub topic.
    Args:
         event (dict): Event payload.
         context (google.cloud.functions.Context): Metadata for the event.
    """
    try:
        attrs = cloud_event.data['message']['attributes']
        text_message = base64.b64decode(cloud_event.data["message"]["data"]).decode('utf-8', 'replace')
        print(f'event message: {text_message}')
        print(f'event attrs: {attrs}')
        type_url = attrs.get('type_url')
        handler = HANDLERS.get(type_url)
        if handler:
            ms_teams_pl = handler(text_message, attrs)
        else:
            ms_teams_pl = handle_unknown(text_message, attrs)
        requests.post(os.environ['MS_TEAMS_WEBHOOK'], json=ms_teams_pl)
    except Exception:
        print(f'event context: {cloud_event}')
        raise
