package org.example.tariffchange.order.api;

/** The body of every error answer, served as application/problem+json. */
public record ProblemBody(int status, String code, String detail) {}
