from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse
from .models import BlogPost

class BlogFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = get_user_model().objects.create_user('mina', password='Test-password-2026')
        cls.other = get_user_model().objects.create_user('kai', password='Test-password-2026')
        cls.post = BlogPost.objects.create(title='Original', text='Public text', owner=cls.author)

    def test_public_pages_and_assets(self):
        for url in ['/', '/index.html', self.post.get_absolute_url(), reverse('login')]:
            self.assertEqual(self.client.get(url).status_code, 200)
        self.assertContains(self.client.get('/'), 'Original')
        self.assertContains(self.client.get('/'), '/static/blog.css')
        self.assertContains(self.client.get(self.post.get_absolute_url()), 'Public text')

    def test_guest_must_login_for_get_and_post(self):
        for url in [reverse('blogs:new'), reverse('blogs:edit', args=[self.post.pk])]:
            for method in [self.client.get, self.client.post]:
                self.assertEqual(method(url).status_code, 302)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_create_sets_owner_ignoring_forged_owner(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse('blogs:new'), {'title':'New', 'text':'Saved', 'owner':self.other.pk})
        post = BlogPost.objects.get(title='New')
        self.assertRedirects(response, post.get_absolute_url())
        self.assertEqual(post.owner, self.author)
        self.assertEqual(post.text, 'Saved')

    def test_author_edits_same_record_and_preserves_creation(self):
        self.client.force_login(self.author)
        url = reverse('blogs:edit', args=[self.post.pk])
        self.assertContains(self.client.get(url), 'Original')
        created = self.post.date_added
        response = self.client.post(url, {'title':'Updated', 'text':'Changed'})
        self.assertRedirects(response, self.post.get_absolute_url())
        self.post.refresh_from_db()
        self.assertEqual((self.post.title, self.post.text), ('Updated', 'Changed'))
        self.assertEqual(self.post.date_added, created)
        self.assertEqual(self.post.owner, self.author)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_other_user_cannot_get_or_submit_edit(self):
        self.client.force_login(self.other)
        url = reverse('blogs:edit', args=[self.post.pk])
        self.assertEqual(self.client.get(url).status_code, 403)
        response = self.client.post(url, {'title':'Hacked', 'text':'Hacked'})
        self.assertContains(response, '只有文章作者', status_code=403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Original')

    def test_invalid_form_does_not_save(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse('blogs:new'), {'title':' ', 'text':''})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_html_is_escaped(self):
        self.post.text = '<script>alert(1)</script>'
        self.post.save()
        self.assertContains(self.client.get(self.post.get_absolute_url()), '&lt;script&gt;')

    def test_csrf_required_and_logout_is_post_only(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.author)
        self.assertEqual(client.post(reverse('blogs:new'), {'title':'x','text':'x'}).status_code, 403)
        self.assertEqual(client.get(reverse('logout')).status_code, 405)

    def test_admin_creation_assigns_owner(self):
        admin = get_user_model().objects.create_superuser('admin', password='Test-password-2026')
        self.client.force_login(admin)
        response = self.client.post(reverse('admin:blogs_blogpost_add'), {'title':'Admin post', 'text':'From admin', '_save':'Save'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.get(title='Admin post').owner, admin)

    def test_missing_article_is_404(self):
        self.assertEqual(self.client.get('/posts/999999/').status_code, 404)

    def test_project_links_and_filters(self):
        project = BlogPost.objects.create(title='Search project', text='Project body', owner=self.author, category='project', demo_url='http://123.57.68.156:8001/', github_url='https://github.com/example/example')
        response = self.client.get('/?category=project')
        self.assertContains(response, project.title)
        self.assertNotContains(response, 'Original')
        self.assertContains(response, 'href="http://123.57.68.156:8001/"')
        self.assertContains(self.client.get(project.get_absolute_url()), 'href="https://github.com/example/example"')
        self.assertNotContains(self.client.get('/?category=journal'), project.title)
        self.assertRedirects(self.client.get('/work.html'), '/?category=project')

    def test_unsafe_project_url_is_rejected(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse('blogs:new'), {'title':'Unsafe', 'text':'Body', 'demo_url':'javascript:alert(1)'})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors.get('demo_url'))
        self.assertFalse(BlogPost.objects.filter(title='Unsafe').exists())
