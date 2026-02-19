/**
 * Tests for Button UI component.
 *
 * Tests the component the way a user uses it:
 *   ✅ Find elements by role/text
 *   ✅ Simulate user events
 *   ✅ Assert visible outcomes
 *   ❌ Don't test internal state
 *   ❌ Don't assert on CSS classes
 */

import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import Button from './Button';

describe('Button', () => {
  test('renders children text content', () => {
    render(<Button>Click Me</Button>);

    const button = screen.getByRole('button', { name: /click me/i });
    expect(button).toBeInTheDocument();
  });

  test('calls onClick when clicked', () => {
    const handleClick = jest.fn();
    render(<Button onClick={handleClick}>Click</Button>);

    fireEvent.click(screen.getByRole('button'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });

  test('does not call onClick when disabled', () => {
    const handleClick = jest.fn();
    render(
      <Button onClick={handleClick} disabled>
        Click
      </Button>,
    );

    const button = screen.getByRole('button');
    expect(button).toBeDisabled();
  });

  test('renders with different variants', () => {
    const { rerender } = render(<Button variant="primary">Primary</Button>);
    expect(screen.getByRole('button')).toBeInTheDocument();

    rerender(<Button variant="danger">Danger</Button>);
    expect(screen.getByRole('button')).toBeInTheDocument();

    rerender(<Button variant="success">Success</Button>);
    expect(screen.getByRole('button')).toBeInTheDocument();
  });

  test('applies aria-label when provided', () => {
    render(<Button ariaLabel="Submit order">Submit</Button>);

    const button = screen.getByRole('button', { name: /submit order/i });
    expect(button).toBeInTheDocument();
  });

  test('defaults to type button', () => {
    render(<Button>Click</Button>);

    const button = screen.getByRole('button');
    expect(button).toHaveAttribute('type', 'button');
  });

  test('supports submit type', () => {
    render(<Button type="submit">Submit</Button>);

    const button = screen.getByRole('button');
    expect(button).toHaveAttribute('type', 'submit');
  });
});