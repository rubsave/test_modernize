"""문의 — notes/keep.md 「문의」 한 줄. 기대값: tests/expected/contact.json (원본이 낸 출력)."""
from django.apps import apps
from django.core import mail

from tests import observe
from tests.base import FeatureTestCase, load_expected

EXPECTED = load_expected('contact')


class ContactTests(FeatureTestCase):

    # - 문의 `/contact-us/`에서 제목 · 이름 · 이메일 · 내용을 채워 보낸다 → 「Thanks! We've received your message and will get back to you shortly.」 화면이 뜬다
    # 보내기 전 화면의 입력 칸 이름, 감사 화면, 저장된 제출(예제 데이터 1건 + 방금 1건), 알림 메일을 견준다.
    def test_24_send_message_shows_thanks(self):
        self.assertEqual(observe.contact_form(self.client), EXPECTED['form'])
        Submission = apps.get_model('wagtailforms', 'FormSubmission')
        self.assertEqual(Submission.objects.count(), EXPECTED['sent']['submissions_before'])

        response = self.client.post('/contact-us/', EXPECTED['sent']['post'])

        self.assertEqual(observe.contact_thanks(response), EXPECTED['sent']['thanks'])
        self.assertIn("Thanks! We've received your message and will get back to you shortly.",
                      observe.contact_thanks(response)['text'])
        self.assertEqual(Submission.objects.count(), EXPECTED['sent']['submissions_after'])
        saved = Submission.objects.order_by('-id').first().get_data()
        saved.pop('submit_time', None)
        self.assertEqual(saved, EXPECTED['sent']['saved_data'])
        self.assertEqual([m.subject for m in mail.outbox], EXPECTED['sent']['mail_subjects'])
        self.assertEqual([m.to for m in mail.outbox], EXPECTED['sent']['mail_to'])
