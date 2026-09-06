import { Component, input } from '@angular/core';

@Component({
  selector: 'app-form-feedback',
  template: `
    @if (error()) {
      <p class="error">{{ error() }}</p>
    }
    @if (success()) {
      <p class="success">{{ success() }}</p>
    }
  `,
})
export class FormFeedback {
  error = input<string | null>(null);
  success = input<string | null>(null);
}
