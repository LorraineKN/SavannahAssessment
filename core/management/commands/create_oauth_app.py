from django.core.management.base import BaseCommand
from oauth2_provider.models import Application


class Command(BaseCommand):
    help = 'Create OAuth2 application for API access'

    def add_arguments(self, parser):
        parser.add_argument(
            '--name',
            type=str,
            default='Customer Orders API Client',
            help='Application name'
        )
        parser.add_argument(
            '--client-type',
            type=str,
            choices=['confidential', 'public'],
            default='confidential',
            help='Client type'
        )

    def handle(self, *args, **options):
        client_type = Application.CLIENT_CONFIDENTIAL if options['client_type'] == 'confidential' else Application.CLIENT_PUBLIC
        
        application = Application.objects.create(
            name=options['name'],
            client_type=client_type,
            authorization_grant_type=Application.GRANT_CLIENT_CREDENTIALS,
        )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created OAuth2 application: {application.name}')
        )
        self.stdout.write(f'Client ID: {application.client_id}')
        self.stdout.write(f'Client Secret: {application.client_secret}')
        self.stdout.write('\nUse these credentials to obtain access tokens.')
        
        # Example curl command
        self.stdout.write('\nExample token request:')
        self.stdout.write(f'''
curl -X POST http://localhost:8000/o/token/ \\
  -H "Content-Type: application/x-www-form-urlencoded" \\
  -d "grant_type=client_credentials&client_id={application.client_id}&client_secret={application.client_secret}"
        '''.strip())