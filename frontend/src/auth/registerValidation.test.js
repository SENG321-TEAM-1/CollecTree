import assert from 'node:assert/strict';
import test from 'node:test';
import { validateRegistration } from './registerValidation.js';

const emailError = (email) =>
  validateRegistration({ username: 'ata_minigt', email, password: 'password123' }).email;

test('valid email addresses are accepted', () => {
  for (const email of ['ata@collectree.dev', 'a.b+c@mail.example.com.tr']) {
    assert.equal(emailError(email), undefined, email);
  }
});

test('invalid email addresses are refused', () => {
  for (const email of ['ata', 'ata@', '@mail.com', 'ata@mail', 'a b@mail.com', 'a@b@c.com', 'a@b..c', 'a@b.c.']) {
    assert.equal(emailError(email), 'Enter a valid email address.', email);
  }
});

test('a very long invalid email address is checked quickly', () => {
  const start = performance.now();
  assert.equal(emailError(`a@${'a.'.repeat(50_000)}@`), 'Enter a valid email address.');
  assert.ok(performance.now() - start < 500);
});
