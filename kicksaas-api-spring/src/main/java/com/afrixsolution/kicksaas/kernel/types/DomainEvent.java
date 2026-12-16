// SPDX-License-Identifier: Apache-2.0
package com.afrixsolution.kicksaas.kernel.types;

/**
 * A fact that happened in an aggregate, named in the past tense. Each aggregate declares a sealed
 * interface that extends this one and lists its events.
 */
public interface DomainEvent {}
